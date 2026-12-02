package main

import "C"

//export GetVersion
func GetVersion() *C.char {
	version := "1.1.1"
	return C.CString(version)
}
