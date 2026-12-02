# domain
Plain data objects: Item, Person, Note, IngestRun. No storage or I/O logic.
Owns stable id hashing (normalized owner key + normalized task text; due date and source excluded).
