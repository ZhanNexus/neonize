package main

import "C"

//export GetVersion
func GetVersion() *C.char {
	version := "1.0.2"
	return C.CString(version)
}
