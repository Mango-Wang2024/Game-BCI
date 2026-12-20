# BCI Unity Game
## Demo
Built a real-time cVEP-based brain-computer interface (BCI) system that detects the visual target a user is focusing on and sends the decoded command to a Unity simulation, where a vehicle automatically navigates to the selected target.

Repositories used by this demo:

- [cVEP-Unity](https://github.com/Mango-Wang2024/cVEP-Unity): The Python backend containing the cVEP decoder, speller, configuration files, and data pipeline.
- [cvep-orchestrator](https://github.com/VarshaRdas/cvep-orchestrator): A standalone orchestrator that automates the zero-training cVEP Unity startup workflow. It coordinates the existing Dareplane decoder and Unity speller modules, waits for live OpenBCI EEG over LSL, launches Unity, and sends the commands that would otherwise be clicked manually in Control Room.

https://github.com/user-attachments/assets/c96b3f29-19fc-4997-954b-4203ca7358d5

## Overview

The system reads the player's electroencephalography (EEG) signal, works out which of 16 flickering targets the
player is looking at, and sends that target to the game. It needs **no calibration session**: a new player can
start immediately.

## How it works

![System overview](docs/figures/system_overview.png)

**Figure 1. System overview.**
**a**, Closed-loop architecture. The headset streams the electroencephalography (EEG) signal over the Lab Streaming
Layer (LSL) to the decoder, the game sends trial markers over the User Datagram Protocol (UDP), and the decoder returns
the predicted target to the game. The calibration path (recording a session to an Extensible Data Format (XDF) file and
training a person-specific model) is optional: the game is normally played without calibration.
**b**, One trial is one selection. In the first trial the targets flicker for the full 12 s (warm-up, no early stopping).
In later trials the decoder checks its confidence every 0.1 s from 7.0 s on and decides as soon as it reaches 95 %,
at the latest after 8.4 s (early stopping).
**c**, Each target flickers with its own pseudo-random binary code (code-modulated visual evoked potentials, c-VEP).
The codes are known to the decoder, which is what makes decoding without calibration possible.
**d**, The decoder, unsupervised reconvolution canonical correlation analysis (urCCA), fits its model on the EEG of the
current trial and selects the code that explains the EEG best.

| Component | Implementation |
|---|---|
| Stimulus | 16 targets, modulated Gold codes, 126 bits at 60 Hz (one cycle = 2.1 s) |
| Recording | OpenBCI Cyton, 8 EEG channels, streamed with the Lab Streaming Layer (LSL) |
| Preprocessing | 50 Hz notch, 6 to 40 Hz band-pass, resampled to 60 Hz |
| Decoder | urCCA from the `pyntbci` library, zero training, one decision per trial, early stopping between 7.0 and 8.4 s |
| Game | Unity; 2D target view for selection, 3D view in which the car drives to the decoded target |
| Communication | User Datagram Protocol (UDP) messages between Unity and the decoder |

## How the decoder behaves

Three properties of the current configuration are worth knowing, because they determine the performance.

1. **It is zero-training.** The decoder is never calibrated on the player. It knows only the 16 flicker codes
   and learns the player's brain response from the EEG of the trial it is decoding.
2. **Every trial is decoded on its own.** Nothing learned in one trial is carried over to the next
   (`zero_training_cumulative_updates = false` in the decoder configuration). The last trial of a session is
   therefore decoded exactly as well as the first.
3. **Accuracy is set by the trial length.** Because the model is fitted on a single trial, longer trials give
   more flashes to learn from. In our online tests with 16 trials per condition, 6 were correct with 4.2 s trials,
   9 with 6.3 s and 14 with 8.4 s (single sessions). This is why the game keeps trials long: early stopping is only allowed
   after 7.0 s, a trial ends at 8.4 s at the latest, and the first trial is a 12 s warm-up.

## Offline validation and outlook

The decoder was validated offline on a public dataset of 30 people (Thielen et al. 2021) in a separate repository,
[cvep-rcca-vs-deep](https://github.com/Mango-Wang2024/cvep-rcca-vs-deep), which also compares it with a deep neural network (EEGNet).

![Offline validation](docs/figures/offline_validation.png)

**Figure 2. Offline validation on public data (30 people, 19 targets).**
Left, the calibrated variant (rCCA) reproduces published accuracy. The 0.15 s delay used in the live system
compensates a hardware lag of this setup and does not transfer to other datasets.
Right, the zero-training variant used in this game (solid lines) needs long trials, as observed online.
Letting it learn across trials (dashed lines) makes short trials sufficient.

This points to two improvements for the game, neither of which needs a calibration session:

- **Learning across trials.** On the public data this raised accuracy from 58 % to 71 % with 4.2 s trials and from 83 % to 97 % with 10.5 s trials.
- **Starting from a model trained on other people.** A calibrated model transferred to unseen people reached 75 % with 4.2 s trials, compared with 57 % for the zero-training decoder.

## Repositories

| Repository | Content |
|---|---|
| Game-BCI (this repository) | Unity game: stimulus presentation, trial logic, car navigation |
| [cVEP-Unity](https://github.com/Mango-Wang2024/cVEP-Unity) | Python back end: decoder, configuration files and data pipeline |
| [cvep-orchestrator](https://github.com/VarshaRdas/cvep-orchestrator) | Automates the start-up: waits for the EEG stream, launches Unity and sends the start commands |
| [cvep-rcca-vs-deep](https://github.com/Mango-Wang2024/cvep-rcca-vs-deep) | Offline validation on public data and comparison with EEGNet |

## Running the system

Installation and step-by-step operation (OpenBCI configuration, decoder start-up, Game Mode and Test Mode)
are described in **[docs/SETUP.md](docs/SETUP.md)**.

## References

- Thielen J., Marsman P., Farquhar J., Desain P. (2021). From full calibration to zero training for a code-modulated visual evoked potentials for brain-computer interface. *Journal of Neural Engineering* 18, 056007. <https://doi.org/10.1088/1741-2552/abecef>
- Thielen J., Sosulski J., Tangermann M. (2024). Exploring new territory: calibration-free decoding for c-VEP BCI. arXiv:2403.15521. <https://arxiv.org/abs/2403.15521>
