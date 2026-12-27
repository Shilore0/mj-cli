PY ?= python3

.PHONY: heroes help test assets package deb rpm smoke install install-local uninstall clean

help:
	@echo "make heroes   重建复联静音动画（需要 Pillow）"
	@echo "make test     跑单元测试"
	@echo "make assets   重建素材（需要 ffmpeg）"
	@echo "make package  打 deb + rpm 并自检"
	@echo "make smoke    在 Linux 上安装→校验→卸载（需要 sudo）"
	@echo "make install  系统安装到 /opt/mj-cli"
	@echo "make install-local  从当前目录链接到 ~/.local/bin"
	@echo "make clean    清理构建产物与缓存"

test:
	$(PY) -m unittest discover -s tests -v

assets:
	$(PY) scripts/build_assets.py

heroes:
	$(PY) scripts/build_heroes.py

package:
	$(PY) packaging/build_packages.py --verify

deb:
	$(PY) packaging/build_packages.py --deb --verify

rpm:
	$(PY) packaging/build_packages.py --rpm --verify

smoke:
	bash packaging/smoke-test.sh

install:
	./install.sh

install-local:
	./install.sh --current-dir

uninstall:
	./uninstall.sh

clean:
	rm -rf dist build *.egg-info _tmp _pkgcheck _install_test
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
