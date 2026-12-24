.PHONY: build check test serve clean

build:
	python build.py

check:
	python build.py --check

test:
	python -m unittest discover -s tests -v

serve: build
	python -m http.server 8000 --directory public & \
	PID=$$!; \
	trap 'kill $$PID' EXIT INT TERM; \
	sleep 1; \
	open http://localhost:8000/; \
	wait $$PID

clean:
	rm -rf public
