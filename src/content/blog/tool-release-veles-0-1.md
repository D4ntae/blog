---
title: "Tool release - Veles 0.1"
description: "Showcasing a framework for windows loader generation"
date: 2026-12-02
tags:
  - "red team"
  - "malware"
  - "windows"
draft: false
---
## Intro
Trying to write loaders for C2 beacons that execute successfully in environments with EDRs, hardened AppLocker/WDAC policies, or just specific client requests is often a humbling and frustrating experience. That frustration should hopefully come from the fact that someone configured their environment well, not that your tools are brittle, hard to change, or unable to adapt. Another thing that should not happen is for some "one-off" idea you have that works in a specific environment to stay a "one-off" that cannot be reused a year later when you encounter a similar setup. And, in the age of LLMs, your tooling should not be 20k lines of C++ you don't understand. To solve these and other issues, I am presenting a tool I'm calling Veles: https://github.com/D4ntae/veles
## What is Veles
Veles is a loader development framework for Windows that is designed to be used by red teams and penetration testers. It attempts to separate different capabilities and tradecraft into plugins that can be combined into declarative profiles that then produce a final artifact.

The idea is that each novel idea you have or each publicly known capability gets encoded into one of these plugins and can easily be configured and used by your team in the future.

These plugins can also be shared publicly to advance both red team operations and detections of specific behaviors, as they are isolated and can be placed in a controlled environment. AI agents can also operate in a more controlled environment, where they can split their implementations between self-contained units instead of bolting solutions and ideas on top of one another.
## A brief on the architecture
Before I explain each of the plugin categories, it is important to know how Veles structures its loading process. It splits the process into five distinct stages that are linked by standard interfaces. The stages are shown in this very professional diagram:
![Veles loader lifecycle architecture](./assets/diagram.png "Loader lifecycle")

Ultimately, all loaders kind of have to go through these stages (even if some are left empty), as we have to get the payload from somewhere, decode and process it into executable memory, and ultimately tell Windows to execute it. I will call this the loader life cycle. How these steps happen and what else you decide to do between or inside them are what the different plugins allow you to control (along with a bonus category that controls exactly how the artifact is packaged up).

## The different plugins
Plugins are a combination of Python and C code that can change the loader's behavior.
The plugins are currently split into six different types: **arsenal**, **delivery**, **pipeline**, **processor**, **injection**, and **output** plugins. A short description of each is:

- **Arsenal** - different tradecraft that hooks in at a specific point in the loader life cycle. This can be ETW removal, IAT masking, debugger detection, killswitches, etc.
- **Delivery** - controls how the *Fetch* part of the life cycle happens. E.g., the payload can be fetched from a URL over HTTP, from the .rsrc section, as a DLL in the current folder, or using any other method you implement.
- **Pipeline** - runs each defined decoder based on how the payload was initially encoded. E.g., AES decryption, decompression, decoding from a PDF...
- **Processor** - controls how the payload is mapped in memory. This also depends on what your initial payload is: shellcode or a PE.
- **Injection** - controls how the payload is executed. This can be a simple *CreateThread* call or something more complex, like a TpAllocWait.
- **Output** - these plugins control how the final artifact is packaged up. You choose from three core outputs (shellcode, EXE, DLL) and then write Python code that packages it in an appropriate way. A PowerShell script, an EXE, a Word document, or a trojanized application are all examples of what you can do.

Each of these plugins can provide configuration options to operators. These options, along with plugin choices and core options, make up profiles. Profiles are TOML files that define your artifact in a declarative way, which the build system then takes and uses to produce an artifact. These take inspiration from Cobalt Strike's Malleable C2, but with what is hopefully a more intuitive format—sadly, though, without a catchy name yet.

## Let's make a loader
This section assumes you have successfully installed the project by following the [official Veles documentation](https://veles-docs.dantae.dev/).
As an example, a handful of plugins are provided with the repository. These are here to serve as examples and are not exactly intended for production use. The profile I will use is the one provided in the repository as *build.example.toml*, and it builds a shellcode loader that will be output as a simple PowerShell script. There are comments in the config to help you understand the profile, as well as an explanation below of what happens when you try to build it (and what exactly happens with this profile).

```toml
# The plugins we want to use for this profile. There are more available, but only the C code from these will be compiled into the final version.
[plugins]
arsenal = [
    "etw",
    "amsi",
    "sleep",
    "debugger_detection"
]
pipeline = ["aes"]
delivery = "resource"
processor = "shellcode"
injection = "thread"
output = "powershell"

# Settings related to the core build mechanics, like which syscalls to use, which LLVM passes to run (and in what order), etc. payload_type is pretty important, as it is the baseline output of the compiler. If shellcode is selected, it creates a DLL with a prepend loader that you can supply using the provider setting.
[build]
mode = "release"
llvm_passes = ["string_obfuscation", "cff", "instruction_substitution"]
api_hashing = "all"
syscalls = "indirect"
payload_type = "shellcode"

# Specifies the path to the payload and it tries to auto-detect the type based on file extension. If auto-detection fails, you need to manually specify the format.
[payload]
path = "payloads/payload.bin" # specify whatever payload you want
format = "shellcode"

# These settings are specific to each plugin and each plugin exposes what can or cannot be configured.
[arsenal.etw]
mode = "patchless"

[arsenal.amsi]
mode = "patch"

[arsenal.sleep]
mode = "math"
sleep_amount = 5

[arsenal.debugger_detection]
mode = "flags"

[pipeline.aes]
keying_method = "domain"
keying_env_value = "maldev.lab"
```

If we take the above profile, put it in a file called `build.toml`, and run the command `python veles.py build`, we should get a PowerShell script in the `dist` directory. But what exactly happened?

We selected the plugins outlined in the `[plugins]` section of the config, and their code was added to the core of the loader. Through the plugins, we said we want the loader to remove ETW and AMSI, have a way to sleep between steps of the loader, and add some basic debugger detection. We also said we want the payload to be stored in the resource section of the PE, be AES encrypted, be executed by simply calling `CreateThread`, and be output as a PowerShell script. Again, the methods implemented here are not great; they are just supposed to show off what we can do. The build settings set the build mode to release and added some LLVM passes to obfuscate strings and the code. They also specify that if the loader performs a syscall, it should be indirect.

You should explore what you can do with the basic plugins or implement some of your own (or just tell your agent to do it). Maybe you just want to obfuscate a known tool to bypass Defender, so it's enough to run some basic LLVM passes and AES-encrypt your payload. Or maybe you want to create a trojanized version of some Electron app that, on start, will find a .png file containing the payload, which will remove ETW, detect virtual environments, and fix up the call stack before running your C2 agent. The possibilities are, hopefully, limited only by your imagination (and your clients' wishes).

## Benefits for LLMs
Obviously, every blog has to have something about how to use AI with a project, and this one is no exception. While this project wasn't necessarily built for LLMs, I have found it improves some aspects of working with them, specifically because work can be scoped to a single plugin when implementing some capability. This has helped me in two ways so far, but there are probably more you can figure out as you use it.

The first is related to open-weight models. Open-weight models (or even self-hosted ones) leave a lot to be desired in terms of engineering capability compared to frontier models. However, they have one big advantage: they have practically no guardrails. This is obviously very nice if, like me, you have no access to the various CVPs that the frontier labs offer. The scoped nature of Veles means open-weight models can actually complete the task, as it isn't very big and doesn't require a lot of changes across multiple different parts of the codebase. Using GLM 5.3 Flash, I was able to implement quite a few plugins when playing around, so I hope you have the same success with whatever model you are using at the time of reading. A simple way around the guardrails of say GPT 5.6 Sol is that I ask GLM 5.3 Flash to implement the plugin and then have Sol "review" the work. This way, Sol fixes a lot of mistakes and doesn't get tripped up by guardrails.

Another benefit I see is visibility and the ability to understand the code produced. In offensive security, we have a strong need to understand what our code does before we run it in a client network, whether that's because we don't want to get caught or because we don't want to cause damage. Running 10k lines of LLM-generated C code that is supposed to evade EDR could get into dangerous territory. Because Veles gives you a framework to work with, even if you just set up a lab with an EDR and let your agent write the loader using whatever it thinks is good, you should still end up with code you understand and can easily reason through. The agent doesn't have to implement everything in a bespoke way; you change what you need, write some plugins, and are good to go. If you do need to change the base framework, you can still do that in a way that is understandable.

A bonus point, I guess, is that there are plenty of things you might want to do that aren't strictly malicious (e.g., payload compression, execution guardrails, and output formats), so you can even take advantage of frontier intelligence with all the guardrails it has.

Veles is still a new project, and one of the future goals is to make it even more friendly for LLMs through different documentation, skills, and possibly an MCP server that comes with the Docker deployment.

## Conclusion
This project is still in development and probably has some rough edges or things that make no sense. If you find any of those, open an issue or PR on the official GitHub repository. The goal of the tool is to hopefully get community-supplied plugins that implement certain tradecraft, so that it can be both a learning experience (as it keeps the technique confined to an easy-to-understand plugin) and a way to help teams with fewer resources deliver high-quality engagements. If you want to understand some part better, head over to the [official Veles documentation](https://veles-docs.dantae.dev/). If you prefer to just learn by doing, clone the repository and figure out some plugins you can add or what you can mix up with whatever is publicly available.
