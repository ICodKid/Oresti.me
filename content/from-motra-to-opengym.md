---
title: 'From Motra to openGym: Taking Back My Workout Data'
published: 2027-01-01
description: 'When my workout tracking app announced its closure, I decided to migrate my training history and self-host an open-source alternative on my Proxmox homelab.'
image: ''
tags: [Homelab, Self-hosting, Open Source, Proxmox, Docker, Tailscale]
category: Homelab
slug: from-motra-to-opengym
aliases: [/blog/from-motra-to-opengym/]
draft: false
---

I've been using Motra to track my workouts for over a year. It was an app I genuinely enjoyed using, but when I found out it was shutting down, I started looking for an alternative.

Instead of moving to another fitness app and potentially facing the same problem a few years down the line, I thought, why not self-host one?

## Finding openGym

That's when I came across [openGym](https://github.com/DuarteSantos8/openGym), a free and open-source workout tracker that can run on your own server.

It has workout tracking, routines, exercise animations, statistics and bodyweight tracking, as well as a native iPhone and Apple Watch app. What interested me most was being able to own my data without sacrificing the convenience of a modern fitness app.

## Moving my workout history

I didn't want to lose over a year of training progress, so I exported my Motra workout history and converted it into a CSV compatible with openGym.

The conversion included:

- 283 workouts with recorded sets
- 4,754 sets across 47 different exercises
- 55 timed sets
- History from November 2025 to January 2027

The original export also contained a few walks and other sessions without sets, which didn't fit the workout-set importer. Seeing those numbers made me realise how much personal data we accumulate inside these applications without really thinking about where it lives.

## The homelab setup

Since I already have a Proxmox homelab, I created a dedicated Debian 13 virtual machine with two CPU cores, 2 GB of RAM and 16 GB of storage. I deployed openGym with Docker Compose and used my existing Tailscale container as a central gateway, rather than installing Tailscale on every new VM.

The setup consists of:

- **Proxmox** for virtualisation
- **Debian** as the operating system
- **Docker Compose** to run openGym
- **Tailscale** for private remote access and subnet routing
- **Nginx** as a reverse proxy
- **HTTPS** for secure connections and passkey authentication

I wanted to keep the service private, not expose another port to the internet. With Tailscale, I can connect to my server from my phone at the gym and still access other services in my homelab.

Of course, not everything worked on the first attempt. I spent some time troubleshooting a 502 Bad Gateway error, only to realise I had forgotten to reload Nginx after editing its configuration. Classic.

I also configured persistent storage, automatic startup and a DHCP reservation, and made full backups of the application VM and Tailscale gateway. Automating those backups and testing recovery after a reboot are next on my list.

## Why self-hosting matters to me

This project is relatively small compared to some of the things I have worked on, but that's exactly what makes it enjoyable. I get to combine my interests in Linux, networking, cybersecurity and fitness to solve a problem in my own life.

I'm no longer entirely dependent on a company's decisions to continue accessing my workout history. I now control where my data is stored, how it's backed up and who can access it.

There is still maintenance involved, and self-hosting doesn't mean I can forget about security or backups. But I would happily take that responsibility in exchange for having more control over my own data.

A fitness app shutting down gave me another excuse to learn something new, experiment with my homelab and discover a brilliant open-source project.

Not a bad way to start 2027.

**Support open-source projects. Own your data. Keep learning.**
