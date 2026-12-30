package monitor

import (
	"cmp"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"syscall"
)

type mountUsage struct {
	Mount      string  `json:"mount"`
	UsedBytes  uint64  `json:"usedBytes"`
	TotalBytes uint64  `json:"totalBytes"`
	Percent    float64 `json:"percent"`
}

type storageState struct {
	Available bool         `json:"available"`
	Mounts    []mountUsage `json:"mounts"`
}

type sensor struct {
	Kind            string  `json:"kind"`
	Label           string  `json:"label"`
	Celsius         float64 `json:"celsius"`
	WarmCelsius     int     `json:"warmCelsius"`
	HotCelsius      int     `json:"hotCelsius"`
	CriticalCelsius int     `json:"criticalCelsius"`
}

type sensorState struct {
	Available bool     `json:"available"`
	Items     []sensor `json:"items"`
}

type uptimeState struct {
	Available     bool `json:"available"`
	UptimeSeconds int  `json:"uptimeSeconds"`
	ProcessCount  int  `json:"processCount"`
}

func readText(path string) string {
	data, err := os.ReadFile(path)
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(data))
}

func round1(value float64) float64 { return math.Round(value*10) / 10 }

func mountSources() map[string]string {
	result := map[string]string{}
	for _, line := range strings.Split(readText("/proc/self/mountinfo"), "\n") {
		fields := strings.Fields(line)
		separator := slices.Index(fields, "-")
		if separator < 0 || len(fields) < separator+3 || len(fields) < 5 {
			continue
		}
		result[strings.ReplaceAll(fields[4], `\040`, " ")] = fields[separator+2]
	}
	return result
}

// storage reports each configured filesystem once, even when two mounts share it.
func storage(requested json.RawMessage, home string) storageState {
	mounts := []string{"/", "/home"}
	var configured []string
	if json.Unmarshal(requested, &configured) == nil && configured != nil {
		mounts = configured
	}
	sources := mountSources()
	seen := map[string]bool{}
	result := storageState{Mounts: []mountUsage{}}
	for _, mount := range mounts {
		if mount == "~" || strings.HasPrefix(mount, "~/") {
			mount = home + mount[1:]
		}
		mount = filepath.Clean(mount)
		var statistics syscall.Statfs_t
		if syscall.Statfs(mount, &statistics) != nil {
			continue
		}
		total := statistics.Blocks * uint64(statistics.Frsize)
		available := statistics.Bavail * uint64(statistics.Frsize)
		if total == 0 {
			continue
		}
		longest, identity := "", ""
		for candidate, source := range sources {
			if (mount == candidate || strings.HasPrefix(mount, strings.TrimRight(candidate, "/")+"/")) && len(candidate) > len(longest) {
				longest, identity = candidate, source
			}
		}
		if identity == "" {
			var details syscall.Stat_t
			if syscall.Stat(mount, &details) != nil {
				continue
			}
			identity = strconv.FormatUint(details.Dev, 10) + ":" + strconv.FormatUint(total, 10)
		}
		if seen[identity] {
			continue
		}
		seen[identity] = true
		used := total - min(available, total)
		result.Mounts = append(result.Mounts, mountUsage{Mount: mount, UsedBytes: used, TotalBytes: total, Percent: round1(float64(used) * 100 / float64(total))})
	}
	result.Available = len(result.Mounts) > 0
	return result
}

func containsAny(source string, values ...string) bool {
	return slices.ContainsFunc(values, func(value string) bool { return strings.Contains(source, value) })
}

func sensorIdentity(device, label string) (string, string) {
	source := strings.ToLower(device + " " + label)
	switch {
	case containsAny(source, "amdgpu", "nvidia", "nouveau", "gpu"):
		return "gpu", "GPU"
	case containsAny(source, "coretemp", "k10temp", "zenpower", "package", "tdie", "tctl", "cpu"):
		return "cpu", "CPU"
	case containsAny(source, "iwlwifi", "wifi", "wireless"):
		return "wifi", "Wi-Fi"
	case containsAny(source, "nvme"):
		return "nvme", "NVMe"
	case containsAny(source, "acpitz", "pch_", "system"):
		return "system", "System"
	}
	return "generic", cmp.Or(strings.TrimSpace(label), strings.TrimSpace(device), "Sensor")
}

func sensorThresholds(kind string) (int, int, int) {
	switch kind {
	case "nvme":
		return 58, 72, 85
	case "wifi":
		return 55, 70, 85
	case "cpu", "gpu":
		return 65, 80, 95
	}
	return 60, 75, 90
}

func sensorValue(path string) (float64, bool) {
	value, err := strconv.ParseFloat(readText(path), 64)
	if err != nil {
		return 0, false
	}
	if math.Abs(value) > 200 {
		value /= 1000
	}
	return round1(value), value > 0 && value < 150
}

func sensors() sensorState {
	type identity struct{ kind, label string }
	values := map[identity]float64{}
	var order []identity
	add := func(device, label string, value float64) {
		kind, name := sensorIdentity(device, label)
		key := identity{kind, name}
		previous, present := values[key]
		if !present {
			order = append(order, key)
		}
		values[key] = max(value, previous)
	}
	directories, _ := filepath.Glob("/sys/class/hwmon/hwmon*")
	for _, directory := range directories {
		device := cmp.Or(readText(directory+"/name"), filepath.Base(directory))
		inputs, _ := filepath.Glob(directory + "/temp*_input")
		for _, input := range inputs {
			if value, ok := sensorValue(input); ok {
				add(device, cmp.Or(readText(strings.TrimSuffix(input, "_input")+"_label"), device), value)
			}
		}
	}
	if len(values) == 0 {
		inputs, _ := filepath.Glob("/sys/class/thermal/thermal_zone*/temp")
		for _, input := range inputs {
			if value, ok := sensorValue(input); ok {
				zone := cmp.Or(readText(filepath.Dir(input)+"/type"), "Sensor")
				add(zone, zone, value)
			}
		}
	}
	items := []sensor{}
	for _, key := range order {
		warm, hot, critical := sensorThresholds(key.kind)
		items = append(items, sensor{key.kind, key.label, values[key], warm, hot, critical})
	}
	rank := map[string]int{"cpu": 0, "gpu": 1, "system": 2, "wifi": 3, "nvme": 4, "generic": 5}
	slices.SortStableFunc(items, func(a, b sensor) int {
		return cmp.Or(cmp.Compare(rank[a.Kind], rank[b.Kind]), cmp.Compare(b.Celsius, a.Celsius))
	})
	items = items[:min(len(items), 4)]
	return sensorState{Available: len(items) > 0, Items: items}
}

func uptime() uptimeState {
	first, _, _ := strings.Cut(readText("/proc/uptime"), " ")
	seconds, _ := strconv.ParseFloat(first, 64)
	return uptimeState{Available: int(seconds) > 0, UptimeSeconds: max(0, int(seconds)), ProcessCount: len(processIDs())}
}
