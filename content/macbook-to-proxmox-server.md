---
title: Turning an Old MacBook into a Proxmox Server
published: 2025-09-11
description: Bringing a broken 2015 MacBook Pro back to life with Proxmox, TrueNAS and OpenVPN.
slug: macbook-to-proxmox-server
tags: [Homelab, Proxmox, TrueNAS, OpenVPN, Hardware]
category: Homelab
image: /assets/macbook.webp
image_alt: Original photo from my MacBook Proxmox project.
image_caption: The MacBook homelab project.
aliases: [/blog/macbook-to-proxmox-server/, /posts/proxmox-mac/macbook-to-proxmox-server/]
draft: false
---

I had an old 2015 MacBook Pro sitting around for years. Its screen had been broken for a long time, and eventually the laptop stopped booting altogether. Rather than leaving it to collect more dust, I decided to see whether I could give it a second life as a server.

I was already interested in virtualisation and homelabs, so installing Proxmox felt like a good way to turn a piece of forgotten hardware into something useful.

## Bringing the hardware back to life

After opening the laptop, I found a lot of dust and a badly swollen battery. I suspected the battery was preventing the machine from booting.

> **Safety note:** A swollen lithium-ion battery is a fire hazard. Stop using or charging the device and have it handled by a qualified repair professional or approved recycling facility.

Once the faulty battery was out, I removed the damaged display, cleaned the internals and reseated the SSD. To my surprise, the MacBook booted again. It was still slow to start, but the important thing was that I had a working machine.

## Installing Proxmox

I created a bootable USB using [Proxmox VE](https://www.proxmox.com/en/) and installed it on the MacBook.

The installation was straightforward, apart from a small networking mistake. I had configured the wrong router address for DNS, which meant I couldn't download packages. Once I corrected it, the rest of the setup worked.

It was a useful reminder of how something as simple as DNS can make a perfectly healthy system appear broken.

## Building my first services

Once Proxmox was running, I started experimenting with virtual machines and containers.

| Service | Purpose |
| --- | --- |
| TrueNAS | Around 500 GB of storage, two SMB shares and mirrored storage |
| OpenVPN | A dedicated container for remote access to my files |

I experimented with caching and scheduled jobs in TrueNAS. For remote access, I configured OpenVPN and the necessary port forwarding on my router.

At the time, my next planned service was Pi-hole, which I wanted to use for network-wide DNS filtering. A DNS filter can help block unwanted domains, but it isn't a replacement for broader network security.

## What I learned

This was a relatively simple homelab project, but I got to work across hardware, virtualisation, storage and networking in one build.

A computer doesn't necessarily become useless just because it can no longer serve its original purpose. What had started as a broken laptop ended up becoming a useful little server, and a platform for learning more about Linux and infrastructure.

Sometimes the best place to start a homelab is with the hardware you already own.
