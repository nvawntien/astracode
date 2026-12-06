package usecase

import (
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/services/problem/internal/application/port/outbound"
	"go-judge-system/services/problem/internal/domain"
	"go-judge-system/services/problem/internal/domain/entity"
)

func ValidateStoredTrack(p *entity.Problem) error {
	if p == nil || !p.Track.Valid() {
		return domain.ErrInvalidInput
	}
	return nil
}
func DenyPremiumMutation(p *entity.Problem) error {
	if p.Track != contenttrack.DSA {
		return domain.ErrForbidden
	}
	return nil
}

func CatalogTrackSelection(req *contenttrack.Track, staff bool) (outbound.CatalogTracks, error) {
	result := outbound.CatalogTracks{AllowPremium: staff}
	if req != nil {
		if !req.Valid() {
			return result, domain.ErrInvalidInput
		}
		result.Track = *req
	}
	return result, nil
}
