package main

import (
	"context"
	"job_matching/ocr"
)

func main() {
	filePath := "./data/cv/sample.pdf"
	_, err := ocr.ExtractCV(context.Background(), filePath)
	if err != nil {
		panic(err)
	}
	// fmt.Println(out)
}
