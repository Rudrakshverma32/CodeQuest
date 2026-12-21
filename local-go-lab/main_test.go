package main

import "testing"

func TestBatches(t *testing.T) {
	for input, want := range map[string]Report{
		"A=2,B=3,A=2":     {5, 1, 0, 0},
		"A=2,A=3,A=02":    {2, 1, 1, 0},
		"A=100,A=99,a=1,": {100, 0, 0, 2},
		"A=0,=2,A=1=2,?":  {0, 0, 0, 4},
		"X=+3,X=3":        {3, 1, 0, 0},
		"A=3,A=4,A=4,A=3": {3, 1, 2, 0},
	} {
		if got := reconcile(input); got != want {
			t.Errorf("%s got %v want %v", input, got, want)
		}
	}
}
func TestConcurrentBatches(t *testing.T) {
	c := make(chan Report, 12)
	for i := 0; i < 12; i++ {
		go func() { c <- reconcile("A=4,A=4") }()
	}
	for i := 0; i < 12; i++ {
		if got := <-c; got != (Report{4, 1, 0, 0}) {
			t.Fatal(got)
		}
	}
}
