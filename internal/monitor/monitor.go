// Package monitor feeds the desktop widgets, with the same JSON as scripts/system/monitoring-daemon.py.
package monitor

import (
	"encoding/json"
	"io"
	"os"
	"time"
)

type systemInfo struct {
	Available         bool   `json:"available"`
	Kernel            string `json:"kernel"`
	Session           string `json:"session"`
	SnapshotStatus    string `json:"snapshotStatus"`
	SnapshotTimestamp int64  `json:"snapshotTimestamp"`
	UpdatesKnown      bool   `json:"updatesKnown"`
	UpdateCount       int    `json:"updateCount"`
}

type state struct {
	Storage    storageState   `json:"storage"`
	Sensors    sensorState    `json:"sensors"`
	Uptime     uptimeState    `json:"uptime"`
	SystemInfo systemInfo     `json:"systemInfo"`
	Services   serviceReport  `json:"services"`
	Processes  processesState `json:"processes"`
}

type configuration map[string]json.RawMessage

func parseConfiguration(raw string) configuration {
	result := configuration{}
	if json.Unmarshal([]byte(raw), &result) != nil {
		return configuration{}
	}
	return result
}

// enabled accepts both the boolean and the object form of a widget setting.
func (c configuration) enabled(name string) bool {
	raw, present := c[name]
	if !present {
		return true
	}
	var flag bool
	if json.Unmarshal(raw, &flag) == nil {
		return flag
	}
	var object map[string]any
	if json.Unmarshal(raw, &object) != nil {
		return true
	}
	value, present := object["enabled"]
	if !present {
		return true
	}
	switch typed := value.(type) {
	case bool:
		return typed
	case float64:
		return typed != 0
	case string:
		return typed != ""
	}
	return value != nil
}

func (c configuration) option(name, key string) json.RawMessage {
	var object map[string]json.RawMessage
	if json.Unmarshal(c[name], &object) != nil {
		return nil
	}
	return object[key]
}

// Run prints the widget data whenever one of the enabled sections is refreshed.
func Run(output io.Writer, rawConfiguration string) error {
	config := parseConfiguration(rawConfiguration)
	interval := 60
	for _, name := range []string{"sensors", "uptime", "services", "processes"} {
		if config.enabled(name) {
			interval = 1
		}
	}
	current := state{
		Storage:    storageState{Mounts: []mountUsage{}},
		Sensors:    sensorState{Items: []sensor{}},
		SystemInfo: identity(),
		Services:   serviceReport{Items: []serviceStatus{}},
		Processes:  processesState{CPU: []process{}, Memory: []process{}, Limit: 3},
	}
	encoder := json.NewEncoder(output)
	encoder.SetEscapeHTML(false)
	services := &serviceReader{}
	processes := newProcessReader()
	snapshots := make(chan snapshotInfo, 1)
	updates := make(chan updateInfo, 1)
	snapshotRunning, updatesRunning := false, false
	for tick := 0; ; tick += interval {
		changed := false
		select {
		case result := <-snapshots:
			current.SystemInfo.SnapshotStatus, current.SystemInfo.SnapshotTimestamp = result.status, result.timestamp
			snapshotRunning, changed = false, true
		default:
		}
		select {
		case result := <-updates:
			current.SystemInfo.UpdatesKnown, current.SystemInfo.UpdateCount = result.known, result.count
			updatesRunning, changed = false, true
		default:
		}
		if config.enabled("storage") && tick%60 == 0 {
			current.Storage, changed = storage(config.option("storage", "mounts"), os.Getenv("HOME")), true
		}
		if config.enabled("sensors") && tick%5 == 0 {
			current.Sensors, changed = sensors(), true
		}
		if config.enabled("uptime") {
			if tick%60 == 0 {
				current.Uptime, changed = uptime(), true
			}
			if tick%300 == 0 && !snapshotRunning {
				snapshotRunning = true
				go func() { snapshots <- latestSnapshot() }()
			}
			if tick%1800 == 0 && !updatesRunning {
				updatesRunning = true
				go func() { updates <- pendingUpdates() }()
			}
		}
		if config.enabled("services") && tick%15 == 0 {
			current.Services, changed = services.report(config.option("services", "items")), true
		}
		if config.enabled("processes") && tick%3 == 0 {
			current.Processes, changed = processes.report(config.option("processes", "limit")), true
		}
		if changed {
			if err := encoder.Encode(current); err != nil {
				return err
			}
		}
		time.Sleep(time.Duration(interval) * time.Second)
	}
}
