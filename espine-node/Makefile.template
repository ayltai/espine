BOARD    = ESP32-S3
BAUD     = 460800
PORT     = /dev/ttyACM0
FIRMWARE = ~/Downloads/ESP32_GENERIC_S3-20251209-v1.27.0.bin

run:
	PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python main.py

venv:
	python3 -m venv venv

reset: clean upgrade

clean:
	pip uninstall -y -r requirements.txt

upgrade:
	mkdir -p espinenode
	rm -rf ./microdot/*
	cp -r ../../espine/espine-node/microdot ./
	rm -rf ./espinenode/*
	cp -r ../../espine/espine-node/espinenode ./
	cp -f ../../espine/espine-node/Makefile.template ./Makefile
	pip install --upgrade --upgrade-strategy eager --no-cache-dir --prefer-binary -r requirements.txt

outdated:
	pip list --outdated

lint: autopep8 pycodestyle pylint

autopep8:
	PYTHONPATH=. autopep8 -i -r src --global-config setup.cfg

pycodestyle:
	PYTHONPATH=. pycodestyle src

pylint:
	PYTHONPATH=. pylint --recursive=y --fail-under=9.5 src

flash:
	esptool erase-flash
	esptool --chip ${BOARD} -b ${BAUD} --before default-reset --after hard-reset write-flash 0 ${FIRMWARE}

deploy:
	mpremote connect ${PORT} cp -rf ./espinenode :/
	mpremote connect ${PORT} cp -rf ./microdot :/
	mpremote connect ${PORT} cp -rf ./src :/
	mpremote connect ${PORT} cp -f ./main.py :/main.py

rm:
	mpremote connect ${PORT} fs rm :/main.py
	mpremote connect ${PORT} fs rm -r :/src
	mpremote connect ${PORT} fs rm -r :/microdot
	mpremote connect ${PORT} fs rm -r :/espinenode

ls:
	mpremote connect ${PORT} fs ls :/
