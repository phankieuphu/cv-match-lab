package ocr

import (
	"context"
	"fmt"
	"os/exec"
	"strings"
)

type CV struct {
}

func ExtractCV(ctx context.Context, pdfPafilePathth string) (string, error) {
	out, err := exec.CommandContext(ctx, "pdftotext", "-layout", pdfPafilePathth, "-").Output()
	if err != nil {
		return "", fmt.Errorf("extract PDF text: %w", err)
	}
	text := string(out)
	fmt.Println(sliptInoSectios(text))
	return text, nil

}

type Section struct {
	Name  string
	Lines []string
}

func sliptInoSectios(text string) []Section {
	headings := map[string]string{
		"summary":                 "summary",
		"professional summary":    "summary",
		"skills":                  "skills",
		"technical skills":        "skills",
		"experience":              "experience",
		"work experience":         "experience",
		"professional experience": "experience",
		"education":               "education",
		"projects":                "projects",
		"certifications":          "certifications",
		"kỹ năng":                 "skills",
		"kinh nghiệm làm việc":    "experience",
		"học vấn":                 "education",
	}
	var sections []Section
	currentSection := Section{Name: "header"}

	for _, line := range strings.Split(text, "\n") {
		// remove extra spaces and convert to lowercase for comparison
		heading := strings.TrimSuffix(strings.TrimSpace(line), ":")

		// normalize heading by converting to lowercase and removing extra spaces
		heading = strings.ToLower(strings.Join(strings.Fields(heading), " "))

		if name, ok := headings[heading]; ok {
			if len(currentSection.Lines) > 0 {
				sections = append(sections, currentSection)
			}
			currentSection = Section{Name: name, Lines: []string{}}
			continue
		}
		if heading != "" {
			currentSection.Lines = append(currentSection.Lines, line)
		}
	}
	// save the last section (e.g. WORK EXPERIENCE at the end of the CV)
	if len(currentSection.Lines) > 0 {
		sections = append(sections, currentSection)
	}
	return sections
}
