WWith just the CBIR head ->

images → embeddings → FAISS → neighbors

With integration of the Morphology Classifier Head ->

image → embeddings → FAISS → [paths]
                                 ↓
                           Galaxy Catalog
                                 ↓
                        GalaxyResult objects
                                 ↓
                     neighborhood intelligence
