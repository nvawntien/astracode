package handler

import (
	"github.com/gin-gonic/gin"
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/pkg/response"
	"strconv"
)

func (h *Handler) Catalog(private bool) gin.HandlerFunc {
	return func(c *gin.Context) {
		a := actor(c, private)
		limit := 20
		if raw, exists := c.GetQuery("limit"); exists {
			var err error
			limit, err = strconv.Atoi(raw)
			if err != nil || limit < 1 || limit > 50 {
				response.Error(c, response.CodeBadRequest, "limit must be between 1 and 50")
				return
			}
		}
		page, err := h.svc.Catalog(c.Request.Context(), a, contenttrack.Track(c.Query("track")), c.Query("after"), limit, h.now)
		finish(c, response.CodeRetrieved, catalogWire(page), err)
	}
}
func (h *Handler) Read(private, node bool) gin.HandlerFunc {
	return func(c *gin.Context) {
		a := actor(c, private)
		if node {
			v, err := h.svc.ReadNode(c.Request.Context(), a, c.Param("id"), c.Param("node"), h.now)
			finish(c, response.CodeRetrieved, nodeWire(v), err)
			return
		}
		v, err := h.svc.Read(c.Request.Context(), a, c.Param("id"), h.now)
		finish(c, response.CodeRetrieved, roadmapWire(v), err)
	}
}
func (h *Handler) ContinueLearning(c *gin.Context) {
	a := actor(c, true)
	views, err := h.svc.Continue(c.Request.Context(), a, h.now)
	items := make([]roadmapDTO, len(views))
	for i, v := range views {
		items[i] = roadmapWire(v)
	}
	finish(c, response.CodeRetrieved, struct {
		Items []roadmapDTO `json:"items"`
	}{items}, err)
}
func (h *Handler) Follow(c *gin.Context) {
	a := actor(c, true)
	var body followDTO
	if !decode(c, &body) {
		return
	}
	if body.Followed == nil {
		response.Error(c, response.CodeBadRequest, "followed is required")
		return
	}
	err := h.svc.Follow(c.Request.Context(), a, c.Param("id"), *body.Followed, h.now)
	finish(c, response.CodeUpdated, struct {
		Followed bool `json:"followed"`
	}{*body.Followed}, err)
}
func (h *Handler) MarkReading(c *gin.Context) {
	a := actor(c, true)
	var body struct{}
	if !decode(c, &body) {
		return
	}
	err := h.svc.MarkReading(c.Request.Context(), a, c.Param("id"), c.Param("node"), h.now)
	finish(c, response.CodeUpdated, struct {
		ReadingDone bool `json:"reading_done"`
	}{true}, err)
}
