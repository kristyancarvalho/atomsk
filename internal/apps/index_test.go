package apps

import (
	"os"
	"path/filepath"
	"slices"
	"testing"
)

func entry(t *testing.T, root, id string, lines ...string) {
	t.Helper()
	content := "[Desktop Entry]\n"
	for _, line := range lines {
		content += line + "\n"
	}
	path := filepath.Join(root, id+".desktop")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		t.Fatal(err)
	}
}

func ids(entries []Entry) []string {
	var result []string
	for _, item := range entries {
		result = append(result, item.ID)
	}
	return result
}

func TestVisibilityAndTryExecFilters(t *testing.T) {
	t.Setenv("XDG_CURRENT_DESKTOP", "Hyprland")
	root := t.TempDir()
	entry(t, root, "visible", "Type=Application", "Name=Visible", "Exec=true")
	entry(t, root, "nodisplay", "Type=Application", "Name=No display", "Exec=true", "NoDisplay=true")
	entry(t, root, "only-gnome", "Type=Application", "Name=GNOME", "Exec=true", "OnlyShowIn=GNOME;")
	entry(t, root, "not-hyprland", "Type=Application", "Name=Excluded", "Exec=true", "NotShowIn=Hyprland;")
	entry(t, root, "missing", "Type=Application", "Name=Missing", "Exec=true", "TryExec=atomsk-command-that-does-not-exist")
	if got := ids(Entries([]string{root})); !slices.Equal(got, []string{"visible"}) {
		t.Fatalf("got %v", got)
	}
}

func TestHiddenUserEntryShadowsTheSystemEntry(t *testing.T) {
	user, system := t.TempDir(), t.TempDir()
	entry(t, user, "example", "Type=Application", "Name=Hidden", "Exec=true", "Hidden=true")
	entry(t, system, "example", "Type=Application", "Name=System", "Exec=true")
	if got := Entries([]string{user, system}); len(got) != 0 {
		t.Fatalf("got %v", ids(got))
	}
}

func TestRepeatedKeysAndDBusActivation(t *testing.T) {
	root := t.TempDir()
	entry(t, root, "browser", "Type=Application", "Name=Browser", "Exec=true", "StartupWMClass=Old", "StartupWMClass=Browser")
	entry(t, root, "org.example.Bus", "Type=Application", "Name=Bus", "DBusActivatable=true")
	entries := Entries([]string{root})
	if len(entries) != 2 || entries[0].StartupClass != "Browser" || !entries[1].DBusActivatable {
		t.Fatalf("got %+v", entries)
	}
}

func TestCommandDetails(t *testing.T) {
	command, executable, flatpak := commandDetails(`env A=1 /usr/bin/flatpak run --branch=stable "org.example.App" %U`)
	if executable != "flatpak" || flatpak != "org.example.App" {
		t.Fatalf("%q %q %q", command, executable, flatpak)
	}
}

func TestOnlyMappedWindowsAreIndexed(t *testing.T) {
	got := index([]byte(`[{"address":"0xAB","mapped":true,"class":"kitty","workspace":{"id":2}},{"address":"0xcd","mapped":false}]`))
	if len(got) != 1 || got["0xab"].Workspace != 2 || got["0xab"].FocusHistoryID != -1 {
		t.Fatalf("got %+v", got)
	}
}
