.PHONY: check

dist: check chalbin
	mkdir dist || true
	cp chalbin dist/amxiety

check: chalbin
	./chalbin "$$(cat flag.txt)"
	! ./chalbin
	! ./chalbin "galf{__________________________________}"

chalbin: experiment.c cool.s bintrace
	clang experiment.c cool.s -o chalbin

bintrace: tracebin
	./tracebin "galf{__________________________________}"

tracebin: dynamic.h amxtrace.h main.c
	clang main.c -o tracebin

dynamic.h: flag.txt lfsr_twin.py
	python3 lfsr_twin.py > dynamic.h
