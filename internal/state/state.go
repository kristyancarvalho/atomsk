// Package state reports the live system state the shell draws in the bar and the Hub.
// It prints the same JSON lines as scripts/system/state-daemon.py, without starting a process per reading.
package state

import (
	"encoding/json"
	"io"
	"time"
)

type Volume struct {
	Available bool `json:"available"`
	Percent   int  `json:"percent"`
	Muted     bool `json:"muted"`
}

type Network struct {
	Available     bool    `json:"available"`
	Kind          string  `json:"kind"`
	Name          string  `json:"name"`
	Device        string  `json:"device"`
	Enabled       bool    `json:"enabled"`
	Signal        int     `json:"signal"`
	WifiAvailable bool    `json:"wifiAvailable"`
	WifiEnabled   bool    `json:"wifiEnabled"`
	Virtualized   bool    `json:"virtualized"`
	ReceiveKib    float64 `json:"receiveKib"`
	TransmitKib   float64 `json:"transmitKib"`
}

type BluetoothDevice struct {
	Address   string `json:"address"`
	Name      string `json:"name"`
	Connected bool   `json:"connected"`
}

type Bluetooth struct {
	Available bool              `json:"available"`
	Powered   bool              `json:"powered"`
	Connected bool              `json:"connected"`
	Devices   []BluetoothDevice `json:"devices"`
}

type Battery struct {
	Available bool   `json:"available"`
	Percent   int    `json:"percent"`
	Status    string `json:"status"`
}

type Brightness struct {
	Available bool `json:"available"`
	Percent   int  `json:"percent"`
}

type NightMode struct {
	Available bool `json:"available"`
	Enabled   bool `json:"enabled"`
}

type PowerProfile struct {
	Available bool   `json:"available"`
	Mode      string `json:"mode"`
}

type Memory struct {
	Percent int    `json:"percent"`
	Used    uint64 `json:"used"`
	Total   uint64 `json:"total"`
}

type CPU struct {
	Percent int `json:"percent"`
}

type Temperature struct {
	Available bool    `json:"available"`
	Celsius   float64 `json:"celsius"`
}

type Snapshot struct {
	Audio        Volume       `json:"audio"`
	Microphone   Volume       `json:"microphone"`
	Network      Network      `json:"network"`
	Bluetooth    Bluetooth    `json:"bluetooth"`
	Battery      Battery      `json:"battery"`
	Brightness   Brightness   `json:"brightness"`
	NightMode    NightMode    `json:"nightMode"`
	PowerProfile PowerProfile `json:"powerProfile"`
	Memory       Memory       `json:"memory"`
	CPU          CPU          `json:"cpu"`
	Temperature  Temperature  `json:"temperature"`
}

type Options struct {
	Interface  string
	PowerSaver bool
}

// Run writes one snapshot per interval until writing fails.
func Run(output io.Writer, options Options) error {
	interval, probeTicks, slowTicks := time.Second, 3, 5
	if options.PowerSaver {
		interval, probeTicks, slowTicks = 3*time.Second, 1, 2
	}
	audio := &audioClient{}
	system := &busClients{}
	sampler := newSampler()
	encoder := json.NewEncoder(output)
	snapshot := Snapshot{Bluetooth: Bluetooth{Devices: []BluetoothDevice{}}}
	var identity Network
	for tick := 0; ; tick++ {
		if tick%probeTicks == 0 {
			snapshot.Audio = audio.sink()
			snapshot.Microphone = audio.source()
			identity = system.network(options.Interface)
			snapshot.Battery = battery()
			snapshot.Brightness = brightness()
			snapshot.NightMode = system.nightMode()
			snapshot.PowerProfile = system.powerProfile()
		}
		if tick%slowTicks == 0 {
			snapshot.Bluetooth = system.bluetooth()
			snapshot.Temperature = temperature()
		}
		snapshot.Network = sampler.rates(identity, time.Now())
		snapshot.Memory = memory()
		snapshot.CPU = sampler.cpu()
		if err := encoder.Encode(snapshot); err != nil {
			return err
		}
		time.Sleep(interval)
	}
}
