package state

import (
	"math"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

var (
	sysRoot        = "/sys"
	procRoot       = "/proc"
	virtualMachine = virtualized()
)

func readText(path string) string {
	data, err := os.ReadFile(path)
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(data))
}

func virtualized() bool {
	markers := []string{"virtualbox", "vmware", "qemu", "kvm", "bochs", "parallels", "microsoft corporation"}
	for _, name := range []string{"product_name", "sys_vendor", "board_vendor"} {
		identifier := strings.ToLower(readText("/sys/class/dmi/id/" + name))
		for _, marker := range markers {
			if strings.Contains(identifier, marker) {
				return true
			}
		}
	}
	return false
}

func round1(value float64) float64 { return math.Round(value*10) / 10 }

type sampler struct {
	device                string
	received, transmitted uint64
	at                    time.Time
	total, idle           uint64
	seenCPU               bool
}

func newSampler() *sampler { return &sampler{} }

func (s *sampler) rates(identity Network, now time.Time) Network {
	var received, transmitted uint64
	for _, row := range strings.Split(readText(procRoot+"/net/dev"), "\n") {
		name, values, found := strings.Cut(row, ":")
		if !found || strings.TrimSpace(name) != identity.Device {
			continue
		}
		if fields := strings.Fields(values); len(fields) > 8 {
			received, _ = strconv.ParseUint(fields[0], 10, 64)
			transmitted, _ = strconv.ParseUint(fields[8], 10, 64)
		}
		break
	}
	identity.ReceiveKib, identity.TransmitKib = 0, 0
	if elapsed := now.Sub(s.at).Seconds(); !s.at.IsZero() && s.device == identity.Device && elapsed > 0 {
		identity.ReceiveKib = math.Max(0, round1((float64(received)-float64(s.received))/1024/elapsed))
		identity.TransmitKib = math.Max(0, round1((float64(transmitted)-float64(s.transmitted))/1024/elapsed))
	}
	s.device, s.received, s.transmitted, s.at = identity.Device, received, transmitted, now
	return identity
}

func (s *sampler) cpu() CPU {
	line, _, _ := strings.Cut(readText(procRoot+"/stat"), "\n")
	fields := strings.Fields(line)
	if len(fields) < 5 {
		return CPU{}
	}
	var total, idle uint64
	for index, field := range fields[1:] {
		number, err := strconv.ParseUint(field, 10, 64)
		if err != nil {
			return CPU{}
		}
		total += number
		if index == 3 || index == 4 {
			idle += number
		}
	}
	result := CPU{}
	if s.seenCPU && total > s.total {
		busy := float64(total-s.total) - (float64(idle) - float64(s.idle))
		result.Percent = int(math.Round(100 * busy / float64(total-s.total)))
	}
	s.total, s.idle, s.seenCPU = total, idle, true
	return result
}

func memory() Memory {
	values := map[string]uint64{}
	for _, line := range strings.Split(readText(procRoot+"/meminfo"), "\n") {
		fields := strings.Fields(line)
		if len(fields) > 1 {
			values[strings.TrimSuffix(fields[0], ":")], _ = strconv.ParseUint(fields[1], 10, 64)
		}
	}
	total, available := values["MemTotal"], values["MemAvailable"]
	if total == 0 || available > total {
		return Memory{}
	}
	return Memory{Percent: int(math.Round(100 * float64(total-available) / float64(total))), Used: total - available, Total: total}
}

func battery() Battery {
	supplies := os.Getenv("ATOMSK_POWER_SUPPLY_DIR")
	if supplies == "" {
		supplies = sysRoot + "/class/power_supply"
	}
	paths, _ := filepath.Glob(supplies + "/*")
	for _, path := range paths {
		if readText(path+"/type") != "Battery" || readText(path+"/scope") == "Device" {
			continue
		}
		capacity, err := strconv.Atoi(readText(path + "/capacity"))
		status, statusErr := os.ReadFile(path + "/status")
		if err != nil || statusErr != nil {
			continue
		}
		return Battery{Available: true, Percent: capacity, Status: strings.TrimSpace(string(status))}
	}
	return Battery{}
}

// brightness reports the panel backlight, the same device the brightness keys change.
func brightness() Brightness {
	if !installed("brightnessctl") {
		return Brightness{}
	}
	paths, _ := filepath.Glob(sysRoot + "/class/backlight/*")
	for _, path := range paths {
		current, err := strconv.ParseFloat(readText(path+"/brightness"), 64)
		maximum, maximumErr := strconv.ParseFloat(readText(path+"/max_brightness"), 64)
		if err != nil || maximumErr != nil || maximum <= 0 {
			continue
		}
		return Brightness{Available: true, Percent: int(math.Round(current * 100 / maximum))}
	}
	return Brightness{}
}

func temperature() Temperature {
	paths, _ := filepath.Glob(sysRoot + "/class/thermal/thermal_zone*/temp")
	result := Temperature{}
	for _, path := range paths {
		number, err := strconv.ParseFloat(readText(path), 64)
		if err != nil {
			continue
		}
		if number > 1000 {
			number /= 1000
		}
		if number > 0 && number < 125 && number > result.Celsius {
			result = Temperature{Available: true, Celsius: number}
		}
	}
	result.Celsius = round1(result.Celsius)
	return result
}
