// Package content provides original, unpublished staff authoring templates.
// It performs no persistence, automatic seeding, publication or learner reads.
package content

import (
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/services/learning/internal/application"
	"go-judge-system/services/learning/internal/domain"
)

// Templates returns detached definitions in stable display order. All mutable
// slices are newly allocated per call; editing one draft cannot change another.
// Callers must authorize staff before exposing bodies and use the application
// authoring path to persist a draft. Empty Practice is deliberate: these are
// reading-only until content owners supply real problem/quiz references.
func Templates() []application.Definition {
	return []application.Definition{
		{
			ID: "dsa-foundations", Title: "DSA foundations", Track: contenttrack.DSA, Published: false,
			Nodes: []domain.Node{
				{ID: "arrays", Title: "Arrays: indexes, scans and ranges", Reading: arraysReading},
				{ID: "hashmaps", Title: "Hash maps: remembering what a scan has seen", Prerequisites: []string{"arrays"}, Reading: hashmapsReading},
				{ID: "two-pointers", Title: "Two pointers: shrinking a search space", Prerequisites: []string{"arrays"}, Reading: twoPointersReading},
				{ID: "binary-search", Title: "Binary search: finding a boundary", Prerequisites: []string{"arrays"}, Reading: binarySearchReading},
			},
		},
		{
			ID: "os-basics", Title: "OS basics", Track: contenttrack.BeyondLeetcode, Published: false,
			Nodes: []domain.Node{
				{ID: "processes-and-threads", Title: "Processes and threads: isolation and execution", Reading: processesReading},
				{ID: "virtual-memory", Title: "Virtual memory: addresses, pages and faults", Prerequisites: []string{"processes-and-threads"}, Reading: virtualMemoryReading},
				{ID: "synchronization", Title: "Synchronization: protecting shared state", Prerequisites: []string{"processes-and-threads", "virtual-memory"}, Reading: synchronizationReading},
			},
		},
	}
}
