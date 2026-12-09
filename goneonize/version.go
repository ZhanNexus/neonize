package main

import "C"

//export GetVersion
func GetVersion() *C.char {
	version := "1.2.0"
	return C.CString(version)
}
