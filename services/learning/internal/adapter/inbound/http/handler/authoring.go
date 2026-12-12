package handler

import (
	"github.com/gin-gonic/gin"
	"go-judge-system/pkg/response"
	"go-judge-system/services/learning/internal/application"
	"go-judge-system/services/learning/internal/content"
)

func (h *Handler) Save(update bool) gin.HandlerFunc {
	return func(c *gin.Context) {
		a := actor(c, true)
		var body definitionDTO
		if !decode(c, &body) {
			return
		}
		if update {
			if body.idPresent && (body.ID == "" || body.ID != c.Param("id")) {
				response.Error(c, response.CodeBadRequest, "body id must match path id")
				return
			}
			body.ID = c.Param("id")
		}
		var err error
		code := response.CodeCreated
		if update {
			err = h.svc.Update(c.Request.Context(), a, body.definition())
			code = response.CodeUpdated
		} else {
			err = h.svc.Create(c.Request.Context(), a, body.definition())
		}
		finish(c, code, struct {
			ID string `json:"id"`
		}{body.ID}, err)
	}
}
func (h *Handler) Definition(c *gin.Context) {
	a := actor(c, true)
	r, err := h.svc.ReadDefinition(c.Request.Context(), a, c.Param("id"))
	finish(c, response.CodeRetrieved, definitionWire(application.Definition{ID: r.ID, Title: r.Title, Track: r.Track, Published: r.Published, Nodes: r.Nodes}), err)
}
func (h *Handler) Templates(c *gin.Context) {
	definitions := content.Templates()
	items := make([]definitionDTO, len(definitions))
	for i, d := range definitions {
		items[i] = definitionWire(d)
	}
	finish(c, response.CodeRetrieved, struct {
		Items []definitionDTO `json:"items"`
	}{items}, nil)
}
