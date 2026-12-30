package apps

import (
	"encoding/json"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
	"time"

	"github.com/fsnotify/fsnotify"
)

const settle = 350 * time.Millisecond

func watchRoots(watcher *fsnotify.Watcher) {
	for _, root := range Roots() {
		resolved, err := filepath.EvalSymlinks(root)
		if err != nil {
			// Watch the parent so the directory is picked up once it appears.
			watcher.Add(filepath.Dir(root))
			continue
		}
		filepath.WalkDir(resolved, func(path string, item fs.DirEntry, err error) error {
			if err == nil && item.IsDir() {
				watcher.Add(path)
			}
			return nil
		})
	}
}

// Watch prints the application index, then prints it again after every relevant change.
func Watch(output io.Writer) error {
	watcher, err := fsnotify.NewWatcher()
	if err != nil {
		return err
	}
	defer watcher.Close()
	encoder := json.NewEncoder(output)
	encoder.SetEscapeHTML(false)
	watchRoots(watcher)
	if err := encoder.Encode(Entries(Roots())); err != nil {
		return err
	}
	var pending <-chan time.Time
	rewatch := false
	for {
		select {
		case event, open := <-watcher.Events:
			if !open {
				return nil
			}
			info, err := os.Stat(event.Name)
			directory := err == nil && info.IsDir()
			if directory || strings.HasSuffix(strings.ToLower(event.Name), ".desktop") || event.Has(fsnotify.Remove|fsnotify.Rename) {
				rewatch = rewatch || directory
				pending = time.After(settle)
			}
		case <-watcher.Errors:
			rewatch, pending = true, time.After(settle)
		case <-pending:
			if rewatch {
				watchRoots(watcher)
				rewatch = false
			}
			if err := encoder.Encode(Entries(Roots())); err != nil {
				return err
			}
			pending = nil
		}
	}
}
