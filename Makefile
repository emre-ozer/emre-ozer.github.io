.PHONY: build serve clean

build:
	python build.py

serve:
	python build.py
	python -m http.server 8000 --directory public & \
	PID=$$!; \
	trap 'kill $$PID' EXIT INT TERM; \
	sleep 1; \
	open http://localhost:8000/; \
	wait $$PID

clean:
	rm -rf public
