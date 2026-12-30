package apps

import (
	"bufio"
	"encoding/json"
	"io"
	"net"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

// Client is one mapped Hyprland window.
type Client struct {
	Address        string `json:"address"`
	Class          string `json:"class"`
	InitialClass   string `json:"initialClass"`
	Title          string `json:"title"`
	InitialTitle   string `json:"initialTitle"`
	PID            int    `json:"pid"`
	Executable     string `json:"executable"`
	Command        string `json:"command"`
	Xwayland       bool   `json:"xwayland"`
	Workspace      int    `json:"workspace"`
	FocusHistoryID int    `json:"focusHistoryID"`
}

type hyprlandClient struct {
	Address        string `json:"address"`
	Mapped         bool   `json:"mapped"`
	Class          string `json:"class"`
	InitialClass   string `json:"initialClass"`
	Title          string `json:"title"`
	InitialTitle   string `json:"initialTitle"`
	PID            int    `json:"pid"`
	Xwayland       bool   `json:"xwayland"`
	FocusHistoryID *int   `json:"focusHistoryID"`
	Workspace      struct {
		ID int `json:"id"`
	} `json:"workspace"`
}

func hyprlandSocket(name string) string {
	runtime := os.Getenv("XDG_RUNTIME_DIR")
	if runtime == "" {
		runtime = "/run/user/" + strconv.Itoa(os.Getuid())
	}
	return filepath.Join(runtime, "hypr", os.Getenv("HYPRLAND_INSTANCE_SIGNATURE"), name)
}

func processMetadata(pid int) (string, string) {
	directory := "/proc/" + strconv.Itoa(pid)
	executable, command := "", ""
	if target, err := os.Readlink(directory + "/exe"); err == nil {
		executable = filepath.Base(target)
	}
	if data, err := os.ReadFile(directory + "/cmdline"); err == nil {
		first, _, _ := strings.Cut(string(data), "\x00")
		command = base(first)
	}
	return executable, command
}

func index(reply []byte) map[string]Client {
	var windows []hyprlandClient
	result := map[string]Client{}
	if json.Unmarshal(reply, &windows) != nil {
		return result
	}
	for _, window := range windows {
		address := strings.ToLower(window.Address)
		if !window.Mapped || !strings.HasPrefix(address, "0x") || address == "0x0" {
			continue
		}
		executable, command := processMetadata(window.PID)
		focus := -1
		if window.FocusHistoryID != nil {
			focus = *window.FocusHistoryID
		}
		result[address] = Client{
			Address: address, Class: window.Class, InitialClass: window.InitialClass,
			Title: window.Title, InitialTitle: window.InitialTitle, PID: window.PID,
			Executable: executable, Command: command, Xwayland: window.Xwayland,
			Workspace: window.Workspace.ID, FocusHistoryID: focus,
		}
	}
	return result
}

// Clients asks Hyprland for its windows over the control socket.
func Clients() map[string]Client {
	connection, err := net.DialTimeout("unix", hyprlandSocket(".socket.sock"), time.Second)
	if err != nil {
		return map[string]Client{}
	}
	defer connection.Close()
	connection.SetDeadline(time.Now().Add(3 * time.Second))
	if _, err := connection.Write([]byte("j/clients")); err != nil {
		return map[string]Client{}
	}
	reply, err := io.ReadAll(connection)
	if err != nil {
		return map[string]Client{}
	}
	return index(reply)
}

var relevantEvents = []string{"openwindow", "closewindow", "movewindow", "windowtitle", "activewindow", "changefloatingmode"}

func relevant(line string) bool {
	for _, event := range relevantEvents {
		if strings.HasPrefix(line, event) {
			return true
		}
	}
	return false
}

// follow forwards relevant Hyprland events until the connection drops.
func follow(changes chan<- struct{}) {
	for {
		connection, err := net.Dial("unix", hyprlandSocket(".socket2.sock"))
		if err == nil {
			scanner := bufio.NewScanner(connection)
			scanner.Buffer(make([]byte, 64*1024), 1024*1024)
			for scanner.Scan() {
				if relevant(scanner.Text()) {
					select {
					case changes <- struct{}{}:
					default:
					}
				}
			}
			connection.Close()
		}
		time.Sleep(time.Second)
		select {
		case changes <- struct{}{}:
		default:
		}
	}
}

// WatchClients prints the window index after window events and every 15 seconds.
func WatchClients(output io.Writer) error {
	changes := make(chan struct{}, 1)
	go follow(changes)
	encoder := json.NewEncoder(output)
	encoder.SetEscapeHTML(false)
	for {
		if err := encoder.Encode(Clients()); err != nil {
			return err
		}
		select {
		case <-changes:
			// Group the burst of events that one window action produces.
			time.Sleep(80 * time.Millisecond)
			select {
			case <-changes:
			default:
			}
		case <-time.After(15 * time.Second):
		}
	}
}
