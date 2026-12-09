package main

import "C"

//export GetVersion
func GetVersion() *C.char {
	version := "1.2.1"
	return C.CString(version)
}
