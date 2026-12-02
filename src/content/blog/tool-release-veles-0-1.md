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
Trying to write loaders for C2 beacons that execute successfully in environments with EDRs, hardened AppLocker/WDAC policies or just specific client requests is often a humbling and frustrating experience. That frustration should, hopefully, come from the fact that someone configured their environment well, not that your tools are brittle, hard to change or cannot adapt. Another thing that should not happen is that some "one off" idea you have that works in a specific environment really stays a "one off" that cannot be reused again a year later when you encounter a similar setup. And, in the age of LLMs, your tooling should not be 20k lines of C++ you don't understand. To solve these, and other, issues I am presenting a tool I'm calling Veles that you can find on the official repo - https://github.com/D4ntae/veles

## What is Veles
Veles is a loader development framework for Windows that is designed to be used by red teams and penetration testers. It attempts to separate different capabilities and tradecraft into plugins that can be combined into declarative profiles that then produce a final artifact.

The idea is then that each novel idea you have or each publicly known capability that exists gets encoded into one of these plugins and can easily be configured and used by your team in the future.

These plugins can also be shared publicly to both advance red team operations and detections of specific behaviors as they are isolated and can be placed in a controlled environment. AI agents can also operate in a more controlled environment where they can split their implementations between self-contained units instead of bolting on solutions and ideas on top of one another.

## A brief on the architecture
Before I explain each of the plugin categories it is important to know how Veles structures its loading process. It splits it up into 5 distinct stages that are linked up by standard interfaces. The stages are shown on this very professional diagram:

![Veles loader lifecycle architecture](./assets/diagram.png "Loader lifecycle")

Ultimately, all loaders kind of have to go through these stages (even if some are left as empty) as we have to get the payload from somewhere, decode and process it into executable memory and ultimately tell Windows to execute it. I will call this the loader life cycle. How these steps happen, and what more you decided to do between or inside them is what the different plugins allow you to control (and a bonus category that controls exactly how the artifact is packaged up).

## The different plugins
Plugins are a combination of python and C code that can change the loaders behavior.
The plugins are currently split between six different types: **arsenal**, **delivery**, **pipeline**, **processor**, **injection** and **output** plugins. A short description of each is:

- **Arsenal** - different tradecraft that hooks in at a specific point in the loader lifecycle. This can be ETW removeal, IAT masking, debugger detection, killswitches etc.
- **Delivery** - controls how the *Fetch* part of the lifecycle happens. Eg. fetched from a URL over HTTP, from the .rsrc section, as a DLL in the current folder or whatever else you implement.
- **Pipeline** - runs each defined decoder based on how the payload was encoded at first. Eg. AES decryption, decompression, decoded from a PDF...
- **Processor** - how the payload is mapped in memory. This also depends on what your initial payload is, is it shellcode or a PE.
- **Injection** - how the payload is executed. Can be a simple *CreateThread* call or something more complex like a TpAllocWait.
- **Output** - these plugins control how the final artifact is packaged up. You choose from three core outputs (shellcode, exe, dll) and then write python code that packages it up in appropriate ways. A powershell script, an exe, a word document or a trojanized application are all examples of what you can do.

Each of these plugins can provide configuration options to operators and these options, along with plugins choices and core options, make profiles. Profiles are TOML files that define your artifact in a declarable way that the build systems then takes and produces an artifact. These take inspiration from Cobalt Strikes MalleableC2 but with hopefully a more intuitive format, sadly though without  a catchy name yet. 

## Lets make a loader
This section will assume you have successfully installed the project as outlined in the github README. 
As an example, a handful of plugins are provided with the repository. These are here to server as examples and are not exactly intended for production use. The profile I will use is the one provided in the repository as *build.example.toml* and it builds a shellcode loader that will be output as a simple powershell script. So to understand the profile there are comments in the config, but also an explanation below on what happens you try to build a profile (and what exactly happens with this profile).

```toml
# The plugins we want to use for this profile. There are more available, but only the C code of these will be compiled into the final version. 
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

# Settings that are related to the core build mechanics, like what syscalls to use, LLVM passes to run (and in what order) etc. payload_type is pretty important as that is the baseline output of the compiler, if shellcode is selected it creates a dll with a prepend loader that you can supply using the provider setting.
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

If we take the above profile and put it in a file called `build.toml` and run the command `python veles.py build` we should get a powershell script that is created in the `dist` directory. But what exactly happened? 

We selected the plugins outlined in the `[plugins]` section of the config and their code was added to main core of the loader. Through the plugins we said we want the loader to remove ETW and AMSI, have a way to sleep between steps of the loader and add some basic debugger detection, we want the payload to be stored in the resource section of the PE and be AES encrypted, should be executed by just called `CreateThread` and it should output as a PowerShell script. Again, the methods implemented here are not great, they are just supposed to show off what we can do.  The build settings set the build mode to release, added some LLVM passes to obfuscate strings and obfuscate the code and if the loader performs a syscall, it should be indirect.

You should explore what you can do with the basic plugins or implement some of your own (or just tell you agent to do it). Maybe you just want to obfuscate a known tool to bypass defender so its enough to run some basic LLVM passes and AES encrypt you payload. Or maybe you want to create a trojanized version of a some electron app that on start will find a .png file with the payload that will remove ETW and detect virtual environments and fix up the callstack before running you C2 agent. The possibilities are, hopefully, only limited by your imagination (and your clients wishes).

## Benefits for LLMs
Obviously every blog has to have something about how to use AI with a project and this one is not exception. While this project wasn't built necessarily for LLMs I have found it to improve some aspects of working with them, specifically because work can be scoped out to only a single plugin to implement some capability. This has helped me in two ways so far, but there are probably more you can figure out as you use it.

The first is related to open weight models. When working with open weight models (or even self hosted ones), they leave a lot to be desired in terms of engineering capability compared to the frontier. However, they have one big advantage, and that is that they have practically no guardrails. This is obviously very nice, if like me, you have no access to the various CVPs that the frontier labs offer. The scoped nature of Veles means the open weight models can actually complete the task as it isn't very big and doesn't require a lot of changes across multiple different parts of the code base. Using GLM 5.3 flash I was able to implement quite a few plugins when playing around so I hope you have the same success with whatever model you are using at the time of reading.

Another benefit I see is that of visibility and ability to understand the code produced. In offensive security we have a very high requirement in understanding what our code does before we run it in a client network, weather that's because we don't want to get caught or because we don't want to cause damage, and running 10k lines of LLM generated C code that is supposed to evade EDR could get into that dangerous territory. Because Veles gives you a framework to work with, even if you just set up a lab in which there is an EDR and you let your agent write the loader with whatever it thinks is good, you should still end up with code you understand and can easily reason through. The agent doesn't have to implement everything in a bespoke way, you change what you need, write some plugins and are good to go. If you do need to change the base framework you can still do that in a way that is understandable.

A bonus point I guess is that as there are plenty of things you might want to do that aren't strictly malicious (eg. compression for the payload, execution guardrails, output formats) so you can even take advantage of frontier intelligence with all the guardrails it has.

Veles is still a new project and one of the future goals is to make it even more friendly for LLMs, through different documentation, skills and possibly a MCP server that comes with the docker deployment.

## Conclusion
This project is still in development and probably has some rough edges or things that make no sense, if you find any of those file an issue or PR on the official github. Thee goal of the tool is to hopefully get community supplied plugins that implement certain tradecraft so that it can be both a learning experience (as it make the technique confined to an easy to understand plugin) and help teams with less resources deliver high quality engagements. If you want to understand some part better, head on over to the official docs (still a WIP) and if you prefer to just learn by doing clone the repository and figure out some plugins you can add or what you can mix up with whatever is publicly available.
