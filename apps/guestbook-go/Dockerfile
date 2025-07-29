FROM --platform=$BUILDPLATFORM golang:1.20-alpine AS builder

ARG BUILDPLATFORM
ARG TARGETPLATFORM
ARG TARGETOS
ARG TARGETARCH

WORKDIR /app

# Copy source code first to handle go.mod initialization if needed
COPY . .

# Initialize go modules if go.mod doesn't exist or fix existing go.mod
RUN if [ ! -f go.mod ]; then \
        go mod init github.com/kubernetes/examples/guestbook-go && \
        go mod tidy && \
        go get github.com/codegangsta/negroni && \
        go get github.com/gorilla/mux; \
    else \
        go mod tidy; \
    fi

# Build with target architecture specified
RUN CGO_ENABLED=0 GOOS=${TARGETOS} GOARCH=${TARGETARCH} go build -o guestbook-go .

# Use distroless as minimal base image
FROM --platform=$TARGETPLATFORM gcr.io/distroless/static:nonroot
WORKDIR /
COPY --from=builder /app/guestbook-go /guestbook-go
COPY --from=builder /app/public /public
USER nonroot:nonroot

EXPOSE 3000
CMD ["/guestbook-go"]
