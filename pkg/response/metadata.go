package response

import "github.com/gin-gonic/gin"

const metadataKey = "astracode.response.metadata"

// ResponseMetadata carries internal diagnostics without inspecting response data.
type ResponseMetadata struct {
	AppCode       int
	Panicked      bool
	Stream        bool
	StreamOutcome string
}

func Metadata(c *gin.Context) *ResponseMetadata {
	if value, ok := c.Get(metadataKey); ok {
		return value.(*ResponseMetadata)
	}
	value := &ResponseMetadata{}
	c.Set(metadataKey, value)
	return value
}
