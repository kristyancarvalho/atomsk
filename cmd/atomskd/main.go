// Command atomskd is the background data provider of Atomsk Shell.
package main

import (
	"fmt"
	"os"
	"slices"

	"github.com/kristyancarvalho/atomsk/internal/apps"
	"github.com/kristyancarvalho/atomsk/internal/monitor"
	"github.com/kristyancarvalho/atomsk/internal/state"
)

const usage = "usage: atomskd {state [interface] [--power-saver] | apps | clients | monitoring [widgets-json]}"

func run(arguments []string) error {
	if len(arguments) == 0 {
		return fmt.Errorf("%s", usage)
	}
	switch arguments[0] {
	case "state":
		options := state.Options{Interface: "auto", PowerSaver: slices.Contains(arguments[1:], "--power-saver")}
		if len(arguments) > 1 {
			options.Interface = arguments[1]
		}
		return state.Run(os.Stdout, options)
	case "apps":
		return apps.Watch(os.Stdout)
	case "clients":
		return apps.WatchClients(os.Stdout)
	case "monitoring":
		configuration := "{}"
		if len(arguments) > 1 {
			configuration = arguments[1]
		}
		return monitor.Run(os.Stdout, configuration)
	}
	return fmt.Errorf("%s", usage)
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "atomskd:", err)
		os.Exit(1)
	}
}
