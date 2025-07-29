/*
Copyright 2014 The Kubernetes Authors.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
*/

package main

import (
	"encoding/json"
	"net/http"
	"os"
	"strings"
	"sync"

	"github.com/codegangsta/negroni"
	"github.com/gorilla/mux"
)

// InMemoryStore provides a simple thread-safe in-memory storage
type InMemoryStore struct {
	mu    sync.RWMutex
	lists map[string][]string
}

// NewInMemoryStore creates a new in-memory storage
func NewInMemoryStore() *InMemoryStore {
	return &InMemoryStore{
		lists: make(map[string][]string),
	}
}

// GetAll returns all items in a list
func (s *InMemoryStore) GetAll(key string) ([]string, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	
	if list, exists := s.lists[key]; exists {
		// Return a copy to prevent external modification
		result := make([]string, len(list))
		copy(result, list)
		return result, nil
	}
	return []string{}, nil
}

// Add adds an item to a list
func (s *InMemoryStore) Add(key string, value string) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	
	s.lists[key] = append(s.lists[key], value)
	return nil
}

var (
	memoryStore *InMemoryStore
)

func ListRangeHandler(rw http.ResponseWriter, req *http.Request) {
	key := mux.Vars(req)["key"]
	members, err := memoryStore.GetAll(key)
	if err != nil {
		http.Error(rw, err.Error(), http.StatusInternalServerError)
		return
	}
	membersJSON := HandleError(json.MarshalIndent(members, "", "  ")).([]byte)
	rw.Write(membersJSON)
}

func ListPushHandler(rw http.ResponseWriter, req *http.Request) {
	key := mux.Vars(req)["key"]
	value := mux.Vars(req)["value"]
	err := memoryStore.Add(key, value)
	if err != nil {
		http.Error(rw, err.Error(), http.StatusInternalServerError)
		return
	}
	ListRangeHandler(rw, req)
}

func InfoHandler(rw http.ResponseWriter, req *http.Request) {
	info := map[string]string{
		"version": "1.0.0",
		"storage": "in-memory",
	}
	infoJSON := HandleError(json.MarshalIndent(info, "", "  ")).([]byte)
	rw.Write(infoJSON)
}

func EnvHandler(rw http.ResponseWriter, req *http.Request) {
	environment := make(map[string]string)
	for _, item := range os.Environ() {
		splits := strings.Split(item, "=")
		key := splits[0]
		val := strings.Join(splits[1:], "=")
		environment[key] = val
	}

	envJSON := HandleError(json.MarshalIndent(environment, "", "  ")).([]byte)
	rw.Write(envJSON)
}

// New handler to get a specific environment variable
func EnvVarHandler(rw http.ResponseWriter, req *http.Request) {
	varName := mux.Vars(req)["name"]
	value := os.Getenv(varName)
	
	response := map[string]string{"name": varName, "value": value}
	jsonResponse := HandleError(json.MarshalIndent(response, "", "  ")).([]byte)
	rw.Write(jsonResponse)
}

func HandleError(result interface{}, err error) (r interface{}) {
	if err != nil {
		panic(err)
	}
	return result
}

func main() {
	// Initialize the in-memory store
	memoryStore = NewInMemoryStore()

	r := mux.NewRouter()
	r.Path("/lrange/{key}").Methods("GET").HandlerFunc(ListRangeHandler)
	r.Path("/rpush/{key}/{value}").Methods("GET").HandlerFunc(ListPushHandler)
	r.Path("/info").Methods("GET").HandlerFunc(InfoHandler)
	r.Path("/env").Methods("GET").HandlerFunc(EnvHandler)
	r.Path("/env/{name}").Methods("GET").HandlerFunc(EnvVarHandler)

	n := negroni.Classic()
	n.UseHandler(r)
	n.Run(":3000")
}
