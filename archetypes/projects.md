---
title: "{{ replace .File.ContentBaseName "-" " " | title }}"
slug: "{{ .File.ContentBaseName }}"
date: {{ .Date | time.Format "2006-01-02" }}
summary:
role:
stack: []
repo:
demo:
featured: false
cover_image:
draft: true
---
