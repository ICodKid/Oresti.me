---
title: Building and Testing My Pwnagotchi
published: 2025-09-10
description: Exploring wireless security, Raspberry Pi hardware and Linux through a hands-on Pwnagotchi project.
slug: building-and-testing-my-pwnagotchi
tags: [Wireless Security, Raspberry Pi, Pwnagotchi, Linux]
category: Hardware
image: /assets/pwnagotchi.webp
image_alt: Original photo from my Pwnagotchi project.
image_caption: My Pwnagotchi hardware build.
aliases: [/blog/building-and-testing-my-pwnagotchi/, /posts/pwan/pwnagotchi/]
draft: false
---

I've always been curious about wireless security, but I wanted to do more than just read about it. Pwnagotchi caught my attention because it combines a Raspberry Pi, Linux, wireless security and a little hardware tinkering in one project.

The goal was to understand how wireless authentication works and to learn how to put the theory into practice in an authorised test environment.

## Getting the device running

I started by preparing my Windows machine. That involved sorting out drivers, running updates and making sure it could recognise the Raspberry Pi Zero W properly.

Once the environment was ready, I used the [jayofelony Pwnagotchi project](https://github.com/jayofelony/pwnagotchi) as the starting point for my build.

## Customising the setup

One of my favourite parts of the project was how configurable it was. I used the [Project-Pwnag0dchi guide](https://github.com/SHUR1K-N/Project-Pwnag0dchi) to explore plugins and configuration options.

Along the way, I got more comfortable editing YAML, moving files through SFTP, connecting over SSH and troubleshooting when something didn't work as expected. I also added plugins to display useful statistics.

Those skills were just as valuable as getting the device to run in the first place.

## Testing in an authorised environment

Once the Pwnagotchi was working, I tested it in an environment where I had permission to do so. During one session it recorded more than 2,000 packets, including several WPA handshakes.

The little e-ink display was one of the highlights. Seeing its expressions change as it collected packets made the project surprisingly fun, while the testing itself gave me a better sense of signal strength, movement and the patience involved in wireless experimentation.

> **Ethical scope:** All testing was carried out on networks I was authorised to test. Wireless security tools should only be used within your own network or an explicitly authorised assessment.

## Understanding password strength

I wanted to understand what a captured WPA2 handshake actually represents. During the four-way handshake, the client and access point demonstrate knowledge of shared key material without transmitting the password directly. A captured handshake can allow offline testing of candidate passwords.

In my controlled lab, I used [hcxtools](https://github.com/ZerBea/hcxtools) to prepare the capture and [Hashcat](https://hashcat.net/hashcat/) to test password strength. I also explored public password lists, including [SecLists](https://github.com/danielmiessler/SecLists).

The following commands are retained from my original authorised lab notes:

```bash
hcxpcapngtool -o capture.hc22000 -E essidlist.txt -I identitylist.txt capture.pcapng
```

```bash
hashcat -m 22000 capture.hc22000 /path/to/wordlists/rockyou.txt --status --status-timer=10 --force
```

On the intentionally weak test network, the password was recovered quickly. It was a practical illustration of why long, unique Wi-Fi passwords matter.

## What I learned

This project brought together several areas I enjoy: hardware, networking, Linux and security. I learned more about flashing an image, configuring a device, troubleshooting connectivity and understanding wireless authentication.

More importantly, it reinforced how technical knowledge needs to go hand in hand with ethical responsibility.

Pwnagotchi turned wireless security from something I had mostly read about into something I could explore through a practical project, within a controlled and authorised environment.
