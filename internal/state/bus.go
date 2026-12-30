package state

import (
	"os"
	"os/exec"
	"slices"
	"strings"

	"github.com/godbus/dbus/v5"
)

const (
	networkManager     = "org.freedesktop.NetworkManager"
	networkManagerPath = dbus.ObjectPath("/org/freedesktop/NetworkManager")
	deviceTypeWifi     = uint32(2)
)

type busClients struct {
	system  *dbus.Conn
	session *dbus.Conn
}

func (b *busClients) systemBus() *dbus.Conn {
	if b.system == nil || !b.system.Connected() {
		b.system, _ = dbus.ConnectSystemBus()
	}
	return b.system
}

func (b *busClients) sessionBus() *dbus.Conn {
	if b.session == nil || !b.session.Connected() {
		b.session, _ = dbus.ConnectSessionBus()
	}
	return b.session
}

func properties(connection *dbus.Conn, destination string, path dbus.ObjectPath, iface string) map[string]dbus.Variant {
	values := map[string]dbus.Variant{}
	if connection == nil || path == "/" {
		return values
	}
	object := connection.Object(destination, path)
	if err := object.Call("org.freedesktop.DBus.Properties.GetAll", 0, iface).Store(&values); err != nil {
		return map[string]dbus.Variant{}
	}
	return values
}

func value[T any](values map[string]dbus.Variant, name string) T {
	result, _ := values[name].Value().(T)
	return result
}

type activeConnection struct {
	kind   string
	name   string
	device string
}

// selectConnection prefers Wi-Fi over Ethernet, and the configured interface over both.
func selectConnection(active []activeConnection, preferred string) (activeConnection, bool) {
	if preferred != "" && preferred != "auto" {
		for _, connection := range active {
			if connection.device == preferred {
				return connection, true
			}
		}
		kind := "802-3-ethernet"
		if strings.HasPrefix(preferred, "wl") {
			kind = "802-11-wireless"
		}
		return activeConnection{kind: kind, name: preferred, device: preferred}, true
	}
	var selected activeConnection
	found := false
	for _, connection := range active {
		switch connection.kind {
		case "802-11-wireless":
			return connection, true
		case "802-3-ethernet":
			selected, found = connection, true
		}
	}
	return selected, found
}

func (b *busClients) network(preferred string) Network {
	result := Network{Kind: "disconnected", Name: "Desconectado", Virtualized: virtualMachine}
	connection := b.systemBus()
	manager := properties(connection, networkManager, networkManagerPath, networkManager)
	if len(manager) == 0 {
		return result
	}
	result.WifiEnabled = value[bool](manager, "WirelessEnabled")
	devices := value[[]dbus.ObjectPath](manager, "Devices")
	result.Available = len(devices) > 0
	for _, path := range devices {
		device := properties(connection, networkManager, path, networkManager+".Device")
		if value[uint32](device, "DeviceType") != deviceTypeWifi {
			continue
		}
		result.WifiAvailable = true
		wireless := properties(connection, networkManager, path, networkManager+".Device.Wireless")
		accessPoint := value[dbus.ObjectPath](wireless, "ActiveAccessPoint")
		if strength := value[uint8](properties(connection, networkManager, accessPoint, networkManager+".AccessPoint"), "Strength"); strength > 0 {
			result.Signal = int(strength)
		}
	}
	var active []activeConnection
	for _, path := range value[[]dbus.ObjectPath](manager, "ActiveConnections") {
		details := properties(connection, networkManager, path, networkManager+".Connection.Active")
		entry := activeConnection{kind: value[string](details, "Type"), name: value[string](details, "Id")}
		if attached := value[[]dbus.ObjectPath](details, "Devices"); len(attached) > 0 {
			entry.device = value[string](properties(connection, networkManager, attached[0], networkManager+".Device"), "Interface")
		}
		active = append(active, entry)
	}
	selected, ok := selectConnection(active, preferred)
	if !ok {
		result.Signal = 0
		return result
	}
	result.Available, result.Enabled = true, true
	result.Device, result.Name = selected.device, selected.name
	result.Kind = "ethernet"
	if selected.kind == "802-11-wireless" {
		result.Kind = "wifi"
	}
	if result.Name == "" {
		result.Name = "Ethernet"
		if virtualMachine {
			result.Name = "Rede"
		}
	}
	return result
}

func (b *busClients) bluetooth() Bluetooth {
	result := Bluetooth{Devices: []BluetoothDevice{}}
	connection := b.systemBus()
	if connection == nil {
		return result
	}
	var objects map[dbus.ObjectPath]map[string]map[string]dbus.Variant
	object := connection.Object("org.bluez", "/")
	// NoAutoStart keeps a stopped Bluetooth service stopped.
	if err := object.Call("org.freedesktop.DBus.ObjectManager.GetManagedObjects", dbus.FlagNoAutoStart).Store(&objects); err != nil {
		return result
	}
	paths := make([]dbus.ObjectPath, 0, len(objects))
	for path := range objects {
		paths = append(paths, path)
	}
	slices.Sort(paths)
	for _, path := range paths {
		if adapter, ok := objects[path]["org.bluez.Adapter1"]; ok && !result.Available {
			result.Available = true
			result.Powered = value[bool](adapter, "Powered")
		}
		device, ok := objects[path]["org.bluez.Device1"]
		if !ok || !value[bool](device, "Paired") {
			continue
		}
		connected := value[bool](device, "Connected")
		result.Connected = result.Connected || connected
		result.Devices = append(result.Devices, BluetoothDevice{Address: value[string](device, "Address"), Name: value[string](device, "Alias"), Connected: connected})
	}
	if !result.Available {
		return Bluetooth{Devices: []BluetoothDevice{}}
	}
	return result
}

func (b *busClients) powerProfile() PowerProfile {
	values := properties(b.systemBus(), "net.hadess.PowerProfiles", "/net/hadess/PowerProfiles", "net.hadess.PowerProfiles")
	mode := value[string](values, "ActiveProfile")
	result := PowerProfile{Available: mode != ""}
	switch mode {
	case "power-saver", "balanced", "performance":
		result.Mode = mode
	}
	return result
}

func installed(name string) bool {
	_, err := exec.LookPath(name)
	return err == nil
}

func (b *busClients) nightMode() NightMode {
	result := NightMode{Available: installed("hyprsunset") && installed("systemctl") && os.Getenv("XDG_RUNTIME_DIR") != ""}
	connection := b.sessionBus()
	if !result.Available || connection == nil {
		return result
	}
	var path dbus.ObjectPath
	manager := connection.Object("org.freedesktop.systemd1", "/org/freedesktop/systemd1")
	if manager.Call("org.freedesktop.systemd1.Manager.GetUnit", 0, "atomsk-hyprsunset.service").Store(&path) != nil {
		return result
	}
	state := value[string](properties(connection, "org.freedesktop.systemd1", path, "org.freedesktop.systemd1.Unit"), "ActiveState")
	result.Enabled = state == "active" || state == "reloading"
	return result
}
