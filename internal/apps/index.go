// Package apps indexes desktop entries and Hyprland windows for the launcher and the switcher.
package apps

import (
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"slices"
	"strings"
	"unicode"
)

// Entry is one application, with the same JSON fields as scripts/system/desktop-index.py.
type Entry struct {
	ID               string   `json:"id"`
	Name             string   `json:"name"`
	Comment          string   `json:"comment"`
	Icon             string   `json:"icon"`
	Exec             string   `json:"exec"`
	RawExec          string   `json:"rawExec"`
	Path             string   `json:"path"`
	WorkingDirectory string   `json:"workingDirectory"`
	Terminal         bool     `json:"terminal"`
	DBusActivatable  bool     `json:"dbusActivatable"`
	NoDisplay        bool     `json:"noDisplay"`
	Hidden           bool     `json:"hidden"`
	OnlyShowIn       []string `json:"onlyShowIn"`
	NotShowIn        []string `json:"notShowIn"`
	StartupClass     string   `json:"startupClass"`
	Executable       string   `json:"executable"`
	PrimaryAliases   []string `json:"primaryAliases"`
	Aliases          []string `json:"aliases"`
}

func normalized(value string) string {
	return strings.Map(func(character rune) rune {
		if unicode.IsLetter(character) || unicode.IsNumber(character) {
			return unicode.ToLower(character)
		}
		return -1
	}, value)
}

func home() string {
	directory, _ := os.UserHomeDir()
	return directory
}

// Roots lists the application directories in precedence order.
func Roots() []string {
	dataHome := os.Getenv("XDG_DATA_HOME")
	if dataHome == "" {
		dataHome = filepath.Join(home(), ".local/share")
	}
	dataDirs := os.Getenv("XDG_DATA_DIRS")
	if dataDirs == "" {
		dataDirs = "/usr/local/share:/usr/share"
	}
	roots := []string{filepath.Join(dataHome, "applications")}
	for _, directory := range strings.Split(dataDirs, ":") {
		if directory != "" {
			roots = append(roots, filepath.Join(directory, "applications"))
		}
	}
	roots = append(roots,
		filepath.Join(dataHome, "flatpak/exports/share/applications"),
		filepath.Join(home(), ".local/share/flatpak/exports/share/applications"),
		"/var/lib/flatpak/exports/share/applications")
	var unique []string
	for _, root := range roots {
		if !slices.Contains(unique, root) {
			unique = append(unique, root)
		}
	}
	return unique
}

// section reads the [Desktop Entry] group; a repeated key keeps its last value.
func section(path string) (map[string]string, bool) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, false
	}
	values := map[string]string{}
	found, inside := false, false
	for _, line := range strings.Split(string(data), "\n") {
		line = strings.TrimSpace(line)
		switch {
		case line == "" || line[0] == '#' || line[0] == ';':
		case line[0] == '[' && strings.HasSuffix(line, "]"):
			inside = line == "[Desktop Entry]"
			found = found || inside
		case inside:
			if at := strings.IndexAny(line, "=:"); at > 0 {
				values[strings.TrimSpace(line[:at])] = strings.TrimSpace(line[at+1:])
			}
		}
	}
	return values, found
}

func boolean(values map[string]string, key string) (bool, bool) {
	raw, present := values[key]
	if !present {
		return false, true
	}
	switch strings.ToLower(raw) {
	case "1", "yes", "true", "on":
		return true, true
	case "0", "no", "false", "off":
		return false, true
	}
	return false, false
}

func localized(values map[string]string, key, fallback string) string {
	locale := os.Getenv("LC_ALL")
	for _, name := range []string{"LC_MESSAGES", "LANG"} {
		if locale == "" {
			locale = os.Getenv(name)
		}
	}
	locale, _, _ = strings.Cut(locale, ".")
	locale, _, _ = strings.Cut(locale, "@")
	candidates := []string{locale}
	if language, _, found := strings.Cut(locale, "_"); found {
		candidates = append(candidates, language)
	}
	for _, candidate := range candidates {
		if candidate != "" && values[key+"["+candidate+"]"] != "" {
			return values[key+"["+candidate+"]"]
		}
	}
	if value, present := values[key]; present {
		return value
	}
	return fallback
}

func list(value string) []string {
	items := []string{}
	for _, item := range strings.Split(value, ";") {
		if item != "" {
			items = append(items, item)
		}
	}
	return items
}

func visible(values map[string]string) bool {
	var desktops []string
	for _, desktop := range strings.Split(os.Getenv("XDG_CURRENT_DESKTOP"), ":") {
		if desktop != "" {
			desktops = append(desktops, strings.ToLower(desktop))
		}
	}
	listed := func(items []string) bool {
		return slices.ContainsFunc(items, func(item string) bool { return slices.Contains(desktops, strings.ToLower(item)) })
	}
	if only := list(values["OnlyShowIn"]); len(only) > 0 && !listed(only) {
		return false
	}
	return !listed(list(values["NotShowIn"]))
}

func isExecutable(path string) bool {
	info, err := os.Stat(path)
	return err == nil && info.Mode().IsRegular() && info.Mode().Perm()&0o111 != 0
}

func available(tryExec string) bool {
	if tryExec == "" {
		return true
	}
	words, err := split(tryExec)
	if err != nil || len(words) == 0 {
		return false
	}
	if strings.Contains(words[0], "/") {
		return isExecutable(words[0])
	}
	_, err = exec.LookPath(words[0])
	return err == nil
}

// commandDetails returns the command without field codes, the program it runs and its Flatpak ID.
func commandDetails(command string) (string, string, string) {
	words, err := split(command)
	if err != nil {
		return "", "", ""
	}
	words = slices.DeleteFunc(words, func(word string) bool { return strings.HasPrefix(word, "%") })
	index := 0
	if len(words) > 0 && filepath.Base(words[0]) == "env" {
		for index = 1; index < len(words) && (strings.Contains(words[index], "=") || strings.HasPrefix(words[index], "-")); index++ {
		}
	}
	executable := ""
	if index < len(words) {
		executable = base(words[index])
	}
	flatpak := ""
	if run := slices.Index(words, "run"); executable == "flatpak" && run >= 0 {
		for run++; run < len(words) && strings.HasPrefix(words[run], "-"); run++ {
		}
		if run < len(words) {
			flatpak = words[run]
		}
	}
	return strings.Join(words, " "), executable, flatpak
}

func base(path string) string {
	if path == "" {
		return ""
	}
	return filepath.Base(path)
}

var ignoredAliasParts = []string{"app", "bin", "class", "com", "desktop", "org", "opt", "share", "startup", "usr"}

func aliasSet(values []string) []string {
	result := []string{}
	for _, value := range values {
		if alias := normalized(value); alias != "" && !slices.Contains(result, alias) {
			result = append(result, alias)
		}
	}
	slices.Sort(result)
	return result
}

func parse(path, id string) (Entry, bool) {
	values, ok := section(path)
	if !ok {
		return Entry{}, false
	}
	noDisplay, noDisplayValid := boolean(values, "NoDisplay")
	hidden, hiddenValid := boolean(values, "Hidden")
	if !noDisplayValid || !hiddenValid || values["Type"] != "Application" || noDisplay || hidden || !visible(values) || !available(values["TryExec"]) {
		return Entry{}, false
	}
	command, executable, flatpak := commandDetails(values["Exec"])
	dbus, dbusValid := boolean(values, "DBusActivatable")
	terminal, terminalValid := boolean(values, "Terminal")
	if !dbusValid || !terminalValid || (command == "" && !dbus) {
		return Entry{}, false
	}
	startupClass := values["StartupWMClass"]
	if strings.HasPrefix(startupClass, "@@") {
		startupClass = ""
	}
	name := localized(values, "Name", id)
	stem := strings.TrimSuffix(filepath.Base(path), ".desktop")
	aliases := []string{id, stem, startupClass, executable, flatpak, base(values["TryExec"]), name}
	for _, alias := range slices.Clone(aliases) {
		for _, part := range strings.Split(strings.NewReplacer("-", ".", "_", ".").Replace(alias), ".") {
			if len([]rune(part)) >= 4 && !slices.Contains(ignoredAliasParts, strings.ToLower(part)) {
				aliases = append(aliases, part)
			}
		}
	}
	icon, present := values["Icon"]
	if !present {
		icon = "application-x-executable"
	}
	return Entry{
		ID: id, Name: name, Comment: localized(values, "Comment", ""), Icon: icon,
		Exec: command, RawExec: values["Exec"], Path: path, WorkingDirectory: values["Path"],
		Terminal: terminal, DBusActivatable: dbus, NoDisplay: noDisplay, Hidden: hidden,
		OnlyShowIn: list(values["OnlyShowIn"]), NotShowIn: list(values["NotShowIn"]),
		StartupClass: startupClass, Executable: executable,
		PrimaryAliases: aliasSet([]string{id, startupClass, flatpak}), Aliases: aliasSet(aliases),
	}, true
}

// Entries returns the visible applications; the first root that has an ID wins.
func Entries(roots []string) []Entry {
	entries := []Entry{}
	seen := map[string]bool{}
	for _, root := range roots {
		resolved, err := filepath.EvalSymlinks(root)
		if err != nil {
			continue
		}
		filepath.WalkDir(resolved, func(path string, item fs.DirEntry, err error) error {
			if err != nil || item.IsDir() || !strings.HasSuffix(path, ".desktop") {
				return nil
			}
			relative, err := filepath.Rel(resolved, path)
			if err != nil {
				return nil
			}
			id := strings.TrimSuffix(strings.ReplaceAll(relative, "/", "-"), ".desktop")
			if id == "" || seen[id] {
				return nil
			}
			// An unreadable or invalid file does not shadow a later root.
			if _, ok := section(path); !ok {
				return nil
			}
			seen[id] = true
			if entry, ok := parse(filepath.Join(root, relative), id); ok {
				entries = append(entries, entry)
			}
			return nil
		})
	}
	slices.SortStableFunc(entries, func(a, b Entry) int { return strings.Compare(strings.ToLower(a.Name), strings.ToLower(b.Name)) })
	return entries
}
