package monitor

import (
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"slices"
	"strconv"
	"strings"
	"syscall"
	"time"

	"github.com/godbus/dbus/v5"
)

type snapshotInfo struct {
	status    string
	timestamp int64
}

type updateInfo struct {
	known bool
	count int
}

func commandOutput(timeout time.Duration, name string, arguments ...string) (string, int, bool) {
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()
	command := exec.CommandContext(ctx, name, arguments...)
	command.Env = append(os.Environ(), "LC_ALL=C")
	output, err := command.Output()
	if err != nil {
		var exit *exec.ExitError
		if errors.As(err, &exit) && ctx.Err() == nil {
			return string(output), exit.ExitCode(), true
		}
		return "", -1, false
	}
	return string(output), 0, true
}

func identity() systemInfo {
	desktop := cmp.Or(os.Getenv("XDG_CURRENT_DESKTOP"), os.Getenv("XDG_SESSION_DESKTOP"), "Hyprland")
	desktop, _, _ = strings.Cut(desktop, ":")
	desktop = cmp.Or(strings.TrimSpace(desktop), "Hyprland")
	session := strings.ToLower(strings.TrimSpace(cmp.Or(os.Getenv("XDG_SESSION_TYPE"), "wayland")))
	if session != "" {
		session = strings.ToUpper(session[:1]) + session[1:]
	}
	return systemInfo{
		Available: true, Kernel: "Linux " + readText("/proc/sys/kernel/osrelease"),
		Session: desktop + " / " + session, SnapshotStatus: "unavailable",
	}
}

func latestSnapshot() snapshotInfo {
	unavailable := snapshotInfo{status: "unavailable"}
	if _, err := exec.LookPath("snapper"); err != nil {
		return unavailable
	}
	configurations, code, ran := commandOutput(4*time.Second, "snapper", "--csvout", "--separator", "|", "list-configs")
	if !ran || code != 0 {
		return unavailable
	}
	var names []string
	for _, line := range lines(configurations)[min(1, len(lines(configurations))):] {
		if name, _, _ := strings.Cut(line, "|"); strings.TrimSpace(name) != "" {
			names = append(names, strings.TrimSpace(name))
		}
	}
	if len(names) == 0 {
		return snapshotInfo{status: "none"}
	}
	latest, readable := int64(0), false
	for _, name := range names {
		listing, code, ran := commandOutput(8*time.Second, "snapper", "--csvout", "--separator", "|", "-c", name, "list")
		if !ran || code != 0 {
			continue
		}
		readable = true
		rows := lines(listing)
		if len(rows) == 0 {
			continue
		}
		date := slices.Index(strings.Split(rows[0], "|"), "date")
		if date < 0 {
			continue
		}
		for _, row := range rows[1:] {
			if fields := strings.Split(row, "|"); date < len(fields) {
				if when, err := time.ParseInLocation("2006-01-02 15:04:05", strings.TrimSpace(fields[date]), time.Local); err == nil {
					latest = max(latest, when.Unix())
				}
			}
		}
	}
	switch {
	case latest > 0:
		return snapshotInfo{"available", latest}
	case readable:
		return snapshotInfo{status: "none"}
	}
	return unavailable
}

func lines(text string) []string {
	text = strings.TrimRight(text, "\n")
	if text == "" {
		return nil
	}
	return strings.Split(text, "\n")
}

func countLines(text string) int {
	count := 0
	for _, line := range lines(text) {
		if strings.TrimSpace(line) != "" {
			count++
		}
	}
	return count
}

func pendingUpdates() updateInfo {
	if _, err := exec.LookPath("checkupdates"); err == nil {
		if output, code, ran := commandOutput(30*time.Second, "checkupdates"); ran && (code == 0 || code == 2) {
			return updateInfo{true, countLines(output)}
		}
	}
	if _, err := exec.LookPath("pacman"); err == nil {
		if output, code, ran := commandOutput(8*time.Second, "pacman", "-Qu"); ran && code == 0 {
			return updateInfo{true, countLines(output)}
		}
	}
	return updateInfo{}
}

type serviceItem struct {
	Name  string
	Unit  string
	Scope string
}

type serviceStatus struct {
	Name  string `json:"name"`
	Unit  string `json:"unit"`
	Scope string `json:"scope"`
	State string `json:"state"`
}

type serviceReport struct {
	Available bool            `json:"available"`
	Healthy   bool            `json:"healthy"`
	Items     []serviceStatus `json:"items"`
}

func withType(unit string) string {
	if strings.Contains(unit[strings.LastIndex(unit, "/")+1:], ".") {
		return unit
	}
	return unit + ".service"
}

func serviceScope(raw json.RawMessage) (serviceItem, bool) {
	var name string
	if json.Unmarshal(raw, &name) == nil {
		scope := "system"
		if lower := strings.ToLower(name); lower == "pipewire" || lower == "wireplumber" {
			scope = "user"
		}
		return serviceItem{strings.TrimSuffix(name, ".service"), withType(name), scope}, name != ""
	}
	var object struct {
		Name  *string `json:"name"`
		Unit  string  `json:"unit"`
		Scope string  `json:"scope"`
	}
	if json.Unmarshal(raw, &object) != nil || strings.TrimSpace(object.Unit) == "" {
		return serviceItem{}, false
	}
	unit := strings.TrimSpace(object.Unit)
	label := strings.TrimSuffix(unit, ".service")
	if object.Name != nil {
		label = *object.Name
	}
	scope := "system"
	if object.Scope == "user" {
		scope = "user"
	}
	return serviceItem{strings.TrimSpace(label), withType(unit), scope}, true
}

func serviceState(load, active string) string {
	switch {
	case load == "not-found":
		return "not-found"
	case active == "active":
		return "running"
	case active == "failed":
		return "failed"
	case active == "inactive" || active == "deactivating":
		return "inactive"
	}
	return "unknown"
}

// serviceReader asks systemd over D-Bus instead of running systemctl for each unit.
type serviceReader struct {
	system  *dbus.Conn
	session *dbus.Conn
}

func (r *serviceReader) state(item serviceItem) string {
	target, connect := &r.system, dbus.ConnectSystemBus
	if item.Scope == "user" {
		target, connect = &r.session, dbus.ConnectSessionBus
	}
	if *target == nil || !(*target).Connected() {
		connection, err := connect()
		if err != nil {
			return serviceState("not-found", "unknown")
		}
		*target = connection
	}
	var path dbus.ObjectPath
	manager := (*target).Object("org.freedesktop.systemd1", "/org/freedesktop/systemd1")
	if manager.Call("org.freedesktop.systemd1.Manager.LoadUnit", 0, item.Unit).Store(&path) != nil {
		return serviceState("not-found", "unknown")
	}
	values := map[string]dbus.Variant{}
	unit := (*target).Object("org.freedesktop.systemd1", path)
	if unit.Call("org.freedesktop.DBus.Properties.GetAll", 0, "org.freedesktop.systemd1.Unit").Store(&values) != nil {
		return serviceState("not-found", "unknown")
	}
	load, _ := values["LoadState"].Value().(string)
	active, _ := values["ActiveState"].Value().(string)
	return serviceState(load, active)
}

func (r *serviceReader) report(raw json.RawMessage) serviceReport {
	var configured []json.RawMessage
	json.Unmarshal(raw, &configured)
	report := serviceReport{Items: []serviceStatus{}}
	healthy := true
	for _, entry := range configured {
		item, ok := serviceScope(entry)
		if !ok {
			continue
		}
		state := r.state(item)
		healthy = healthy && state == "running"
		report.Items = append(report.Items, serviceStatus{item.Name, item.Unit, item.Scope, state})
	}
	report.Available = len(report.Items) > 0
	report.Healthy = report.Available && healthy
	return report
}

// clockTicks is USER_HZ, fixed at 100 on the architectures the package builds for.
const clockTicks = 100.0

type process struct {
	PID         int     `json:"pid"`
	Name        string  `json:"name"`
	MemoryBytes int     `json:"memoryBytes"`
	CPUPercent  float64 `json:"cpuPercent"`
}

type processesState struct {
	Available bool      `json:"available"`
	CPU       []process `json:"cpu"`
	Memory    []process `json:"memory"`
	Limit     int       `json:"limit"`
}

func processIDs() []int {
	directory, err := os.Open("/proc")
	if err != nil {
		return nil
	}
	defer directory.Close()
	names, _ := directory.Readdirnames(-1)
	var result []int
	for _, name := range names {
		if pid, err := strconv.Atoi(name); err == nil {
			result = append(result, pid)
		}
	}
	slices.Sort(result)
	return result
}

type processReader struct {
	ticks map[int]int
	at    time.Time
}

func newProcessReader() *processReader { return &processReader{ticks: map[int]int{}, at: time.Now()} }

// statTicks reads user plus system time; the fields are counted after the command name, which may contain spaces.
func statTicks(stat string) (int, bool) {
	fields := strings.Fields(stat[strings.LastIndex(stat, ")")+1:])
	if len(fields) < 13 {
		return 0, false
	}
	user, err := strconv.Atoi(fields[11])
	system, systemErr := strconv.Atoi(fields[12])
	return user + system, err == nil && systemErr == nil
}

func (r *processReader) report(raw json.RawMessage) processesState {
	limit := 3
	var configured float64
	if json.Unmarshal(raw, &configured) == nil && raw != nil {
		limit = max(1, min(6, int(configured)))
	}
	now := time.Now()
	elapsed := max(.001, now.Sub(r.at).Seconds())
	current := map[int]int{}
	snapshot := []process{}
	for _, pid := range processIDs() {
		directory := "/proc/" + strconv.Itoa(pid)
		ticks, ok := statTicks(readText(directory + "/stat"))
		pages := strings.Fields(readText(directory + "/statm"))
		if !ok || len(pages) < 2 {
			continue
		}
		resident, err := strconv.Atoi(pages[1])
		if err != nil {
			continue
		}
		previous, seen := r.ticks[pid]
		if !seen {
			previous = ticks
		}
		current[pid] = ticks
		snapshot = append(snapshot, process{pid, readText(directory + "/comm"), resident * syscall.Getpagesize(), round1(float64(max(0, ticks-previous)) * 100 / clockTicks / elapsed)})
	}
	r.ticks, r.at = current, now
	top := func(compare func(a, b process) int) []process {
		sorted := slices.Clone(snapshot)
		slices.SortStableFunc(sorted, compare)
		return sorted[:min(limit, len(sorted))]
	}
	return processesState{
		Available: len(snapshot) > 0,
		CPU: top(func(a, b process) int {
			return cmp.Or(cmp.Compare(b.CPUPercent, a.CPUPercent), cmp.Compare(b.MemoryBytes, a.MemoryBytes))
		}),
		Memory: top(func(a, b process) int { return cmp.Compare(b.MemoryBytes, a.MemoryBytes) }),
		Limit:  limit,
	}
}
