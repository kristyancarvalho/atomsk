package state

import (
	"os"
	"path/filepath"
	"testing"
	"time"
)

func write(t *testing.T, path, content string) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(content+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
}

func TestBatteryIgnoresPeripheralsAndMains(t *testing.T) {
	supplies := t.TempDir()
	t.Setenv("ATOMSK_POWER_SUPPLY_DIR", supplies)
	write(t, supplies+"/AC/type", "Mains")
	write(t, supplies+"/hidpp_battery_0/type", "Battery")
	write(t, supplies+"/hidpp_battery_0/scope", "Device")
	if got := battery(); got.Available {
		t.Fatalf("peripheral battery reported: %+v", got)
	}
	write(t, supplies+"/ZBAT/type", "Battery")
	write(t, supplies+"/ZBAT/capacity", "57")
	write(t, supplies+"/ZBAT/status", "Charging")
	if got := battery(); got != (Battery{Available: true, Percent: 57, Status: "Charging"}) {
		t.Fatalf("got %+v", got)
	}
}

func TestRatesResetWhenTheDeviceChanges(t *testing.T) {
	root := t.TempDir()
	previous := procRoot
	procRoot = root
	t.Cleanup(func() { procRoot = previous })
	table := func(received string) {
		write(t, root+"/net/dev", "header\nheader\n  wlan0: "+received+" 0 0 0 0 0 0 0 2048 0 0 0 0 0 0 0")
	}
	sample := newSampler()
	start := time.Now()
	table("0")
	sample.rates(Network{Device: "wlan0"}, start)
	table("4096")
	if got := sample.rates(Network{Device: "wlan0"}, start.Add(2*time.Second)); got.ReceiveKib != 2 || got.TransmitKib != 0 {
		t.Fatalf("got %+v", got)
	}
	if got := sample.rates(Network{Device: "eth0"}, start.Add(3*time.Second)); got.ReceiveKib != 0 {
		t.Fatalf("rate carried over to another device: %+v", got)
	}
}

func TestConnectionSelection(t *testing.T) {
	ethernet := activeConnection{kind: "802-3-ethernet", name: "Wired", device: "enp1s0"}
	wifi := activeConnection{kind: "802-11-wireless", name: "Home", device: "wlan0"}
	loopback := activeConnection{kind: "loopback", name: "lo", device: "lo"}
	active := []activeConnection{loopback, ethernet, wifi}
	for preferred, want := range map[string]activeConnection{
		"auto":   wifi,
		"enp1s0": ethernet,
		"wlp9s0": {kind: "802-11-wireless", name: "wlp9s0", device: "wlp9s0"},
	} {
		if got, ok := selectConnection(active, preferred); !ok || got != want {
			t.Errorf("%s: got %+v %v", preferred, got, ok)
		}
	}
	if _, ok := selectConnection([]activeConnection{loopback}, "auto"); ok {
		t.Error("loopback must not count as a connection")
	}
}
