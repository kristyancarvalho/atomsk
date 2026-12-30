package monitor

import (
	"encoding/json"
	"testing"
)

func TestSensorIdentityAndThresholds(t *testing.T) {
	for source, want := range map[[2]string][2]string{
		{"k10temp", "Tctl"}:            {"cpu", "CPU"},
		{"amdgpu", "edge"}:             {"gpu", "GPU"},
		{"iwlwifi_1", "iwlwifi_1"}:     {"wifi", "Wi-Fi"},
		{"nvme", "Composite"}:          {"nvme", "NVMe"},
		{"acpitz", "acpitz"}:           {"system", "System"},
		{"custom-hwmon", "Board Zone"}: {"generic", "Board Zone"},
	} {
		if kind, label := sensorIdentity(source[0], source[1]); kind != want[0] || label != want[1] {
			t.Errorf("%v: got %s %s", source, kind, label)
		}
	}
	if warm, hot, critical := sensorThresholds("nvme"); warm != 58 || hot != 72 || critical != 85 {
		t.Error("nvme thresholds")
	}
}

func TestServiceItemsAndStates(t *testing.T) {
	item, ok := serviceScope(json.RawMessage(`{"unit":"backup.timer","scope":"user"}`))
	if !ok || item.Unit != "backup.timer" || item.Scope != "user" {
		t.Fatalf("got %+v", item)
	}
	if item, _ := serviceScope(json.RawMessage(`"pipewire"`)); item.Unit != "pipewire.service" || item.Scope != "user" {
		t.Fatalf("got %+v", item)
	}
	for _, test := range [][3]string{{"loaded", "active", "running"}, {"loaded", "inactive", "inactive"}, {"loaded", "failed", "failed"}, {"not-found", "inactive", "not-found"}} {
		if got := serviceState(test[0], test[1]); got != test[2] {
			t.Errorf("%v: got %s", test, got)
		}
	}
	report := (&serviceReader{}).report(json.RawMessage(`[]`))
	if report.Available || report.Healthy || report.Items == nil {
		t.Fatalf("got %+v", report)
	}
}

func TestStatTicksSkipsTheCommandName(t *testing.T) {
	if ticks, ok := statTicks("42 (tmux: server) S 1 1 1 0 -1 0 0 0 0 0 30 12 0 0"); !ok || ticks != 42 {
		t.Fatalf("got %d %v", ticks, ok)
	}
}

func TestWidgetSettingsAcceptBothForms(t *testing.T) {
	config := parseConfiguration(`{"sensors":false,"uptime":{"enabled":false},"storage":{}}`)
	if config.enabled("sensors") || config.enabled("uptime") || !config.enabled("storage") || !config.enabled("processes") {
		t.Fatal("unexpected widget state")
	}
}
