package apps

import (
	"errors"
	"strings"
)

var errUnclosed = errors.New("no closing quotation")

// split breaks a command line into words with the POSIX rules of Python's shlex.split,
// which the Python indexer uses, so both produce the same entries.
func split(line string) ([]string, error) {
	var words []string
	var word strings.Builder
	started := false
	runes := []rune(line)
	for index := 0; index < len(runes); index++ {
		character := runes[index]
		switch {
		case character == ' ' || character == '\t' || character == '\r' || character == '\n':
			if started {
				words = append(words, word.String())
				word.Reset()
				started = false
			}
		case character == '\\':
			if index+1 == len(runes) {
				return nil, errors.New("no escaped character")
			}
			index++
			word.WriteRune(runes[index])
			started = true
		case character == '\'' || character == '"':
			started = true
			closed := false
			for index++; index < len(runes); index++ {
				if runes[index] == character {
					closed = true
					break
				}
				if character == '"' && runes[index] == '\\' && index+1 < len(runes) && (runes[index+1] == '"' || runes[index+1] == '\\') {
					index++
				}
				word.WriteRune(runes[index])
			}
			if !closed {
				return nil, errUnclosed
			}
		default:
			word.WriteRune(character)
			started = true
		}
	}
	if started {
		words = append(words, word.String())
	}
	return words, nil
}
