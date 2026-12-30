SHELL := /usr/bin/bash
USER_NAME ?= $(shell id -un)
LANG := en
SUDO ?= sudo

PREFIX ?= /usr/local
DESTDIR ?=
PACKAGE_NAME ?= atomsk-shell
WEBSITE_PORT ?= 4321
GO ?= go
GOFLAGS ?= -trimpath
GO_PACKAGES := ./cmd/... ./internal/...
GO_SOURCES := go.mod go.sum $(shell find cmd internal -name '*.go' ! -name '*_test.go')

.PHONY: build install install-ptbr install-system update uninstall check test lint reload dev-session dev-session-stop media-session media-session-stop media-shots media-tour media-publish website website-up website-down website-logs website-build website-releases-sync help

install:
	$(SUDO) ./install.sh --user "$(USER_NAME)" --lang "$(LANG)"

build: bin/atomskd

bin/atomskd: $(GO_SOURCES)
	CGO_ENABLED=0 $(GO) build $(GOFLAGS) -ldflags='-s -w' -o $@ ./cmd/atomskd

install-ptbr:
	$(MAKE) install LANG=pt-BR

install-system: bin/atomskd
	install -d "$(DESTDIR)$(PREFIX)/bin" "$(DESTDIR)$(PREFIX)/share/atomsk" "$(DESTDIR)$(PREFIX)/share/applications" "$(DESTDIR)$(PREFIX)/share/licenses/$(PACKAGE_NAME)"
	cp -a config themes wallpapers "$(DESTDIR)$(PREFIX)/share/atomsk/"
	install -d "$(DESTDIR)$(PREFIX)/share/atomsk/scripts"
	cp -a scripts/atomsk-shell scripts/atomsk-launcher scripts/hyprism-shell scripts/wallpaper scripts/system scripts/theme "$(DESTDIR)$(PREFIX)/share/atomsk/scripts/"
	find "$(DESTDIR)$(PREFIX)/share/atomsk" -type d -name __pycache__ -prune -exec rm -rf -- {} +
	install -D -m 0755 bin/atomskd "$(DESTDIR)$(PREFIX)/share/atomsk/bin/atomskd"
	scripts/system/install-cli "$(DESTDIR)$(PREFIX)/share/atomsk/scripts" "$(PREFIX)/share/atomsk/scripts"
	install -m 0755 scripts/atomsk-launcher "$(DESTDIR)$(PREFIX)/bin/atomsk-shell"
	ln -sf atomsk-shell "$(DESTDIR)$(PREFIX)/bin/hyprism-shell"
	install -m 0755 scripts/system/media-lock-indicator.py "$(DESTDIR)$(PREFIX)/bin/atomsk-media-lock-indicator"
	install -m 0644 config/applications/atomsk-keyboard-setup.desktop "$(DESTDIR)$(PREFIX)/share/applications/atomsk-keyboard-setup.desktop"
	install -m 0644 config/applications/atomsk-screenshot.desktop "$(DESTDIR)$(PREFIX)/share/applications/atomsk-screenshot.desktop"
	install -d -m 0755 "$(DESTDIR)/etc/pam.d"
	install -m 0644 config/pam/atomsk-lock "$(DESTDIR)/etc/pam.d/atomsk-lock"
	install -m 0644 LICENSE "$(DESTDIR)$(PREFIX)/share/licenses/$(PACKAGE_NAME)/LICENSE"

update:
	$(SUDO) ./install.sh --user "$(USER_NAME)" --lang en --no-packages

uninstall:
	$(SUDO) ./uninstall.sh --user "$(USER_NAME)"

check: lint test

test: build
	$(GO) test $(GO_PACKAGES)
	@home="$$(mktemp -d)"; trap 'rm -rf "$$home"' EXIT; HOME="$$home" env -u XDG_DATA_HOME -u XDG_STATE_HOME -u XDG_CACHE_HOME -u XDG_CONFIG_HOME -u HYPRLAND_INSTANCE_SIGNATURE -u WAYLAND_DISPLAY python3 -m unittest discover -s tests -v

lint:
	bash -n install.sh uninstall.sh scripts/wallpaper scripts/atomsk-shell scripts/hyprism-shell scripts/aur/publish scripts/system/action scripts/system/backend scripts/system/brightness-ddc scripts/system/install-cli scripts/system/install-colloid-theme scripts/system/install-google-sans-flex scripts/system/lock scripts/system/lock-hyprlock scripts/system/lockscreen scripts/system/logout scripts/system/move-or-scroll scripts/system/publish-json scripts/system/recording-backend scripts/system/reload-shell scripts/system/shell-ipc scripts/system/start-shell scripts/system/validate-hyprlock scripts/dev/session
	python3 -m py_compile scripts/atomsk-shell scripts/atomsk-launcher scripts/aur/release-info scripts/theme/generate-theme.py scripts/system/*.py
	@test -z "$$(gofmt -l cmd internal)" || { gofmt -l cmd internal; exit 1; }
	$(GO) vet $(GO_PACKAGES)
	python3 -m json.tool config/user.json >/dev/null
	python3 -m json.tool config/theme/palettes.json >/dev/null
	python3 -m json.tool config/lockscreen/widgets.json >/dev/null
	python3 -m json.tool config/quickshell/i18n/en.json >/dev/null
	python3 -m json.tool config/quickshell/i18n/pt-BR.json >/dev/null

reload:
	atomsk-shell reload

dev-session: build
	./scripts/dev/session start

media-session:
	@scripts/dev/media/pointer/build >/dev/null
	@scripts/dev/media/keyboard/build >/dev/null
	@scripts/dev/media/session start

media-session-stop:
	@scripts/dev/media/session stop

media-shots:
	@python3 scripts/dev/media/shots.py $(SHOTS)

media-tour:
	@python3 scripts/dev/media/tour.py $(SEGMENTS)
	@python3 scripts/dev/media/edit.py

media-publish:
	@python3 scripts/dev/media/publish.py $(PUBLISH)

dev-session-stop:
	./scripts/dev/session stop

website:
	WEBSITE_PORT="$(WEBSITE_PORT)" ./website/dev up

website-up:
	WEBSITE_PORT="$(WEBSITE_PORT)" ./website/dev up-detached

website-down:
	./website/dev down

website-logs:
	./website/dev logs

website-build:
	WEBSITE_PORT="$(WEBSITE_PORT)" ./website/dev build

website-releases-sync:
	./website/dev sync-releases

help:
	@printf '%s\n' \
	  'build         Compile atomskd into bin/' \
	  'install       Install Atomsk Shell in English (LANG may override)' \
	  'install-ptbr  Install Atomsk Shell in Brazilian Portuguese' \
	  'install-system Install immutable files under PREFIX with optional DESTDIR' \
	  'update        Reapply Atomsk Shell while preserving user configuration' \
	  'uninstall     Remove and archive Atomsk-managed files' \
	  'check         Run lint and tests' \
	  'test          Run the automated test suite' \
	  'lint          Validate scripts, Python, and JSON' \
	  'reload        Reload the running Quickshell instance' \
	  'dev-session   Run this checkout in a nested Hyprland window' \
	  'dev-session-stop Stop the nested development session' \
  'media-session Start the isolated capture session (then media-shots, media-tour, media-publish)' \
	  'website       Run the docs website in the foreground (WEBSITE_PORT=4321)' \
	  'website-up    Run the docs website in the background' \
	  'website-down  Stop only the docs website containers' \
	  'website-logs  Follow docs website logs' \
	  'website-build Build the docs website in Docker' \
	  'website-releases-sync Refresh website release notes from GitHub' \
	  'help          Show this help'
