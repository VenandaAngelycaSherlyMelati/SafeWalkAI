"""
SafeWalk AI - Audio Preprocessing Notebook
Audio signal processing for keyword detection and distress analysis
"""

# %%
# Import libraries
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt

# %%
# Generate sample audio signal
# In production: Load from real microphone input
sample_rate = 16000  # 16 kHz
duration = 2  # 2 seconds

# Generate synthetic audio with noise
t = np.linspace(0, duration, int(sample_rate * duration))
# Normal speech frequencies + noise
normal_speech = 0.3 * np.sin(2 * np.pi * 200 * t) + 0.2 * np.sin(2 * np.pi * 400 * t)
noise = 0.1 * np.random.randn(len(t))
audio_signal = normal_speech + noise

print(f"Audio signal shape: {audio_signal.shape}")
print(f"Sample rate: {sample_rate} Hz")
print(f"Duration: {duration} seconds")

# %%
# Normalize audio
max_val = np.max(np.abs(audio_signal))
if max_val > 0:
    audio_normalized = audio_signal / max_val
else:
    audio_normalized = audio_signal

print(f"\nAudio normalized - Min: {audio_normalized.min():.3f}, Max: {audio_normalized.max():.3f}")

# %%
# Apply high-pass filter (remove low-frequency noise)
cutoff_freq = 100  # Hz
nyquist = sample_rate / 2
normalized_cutoff = cutoff_freq / nyquist

if 0 < normalized_cutoff < 1:
    b, a = signal.butter(4, normalized_cutoff, btype='high')
    audio_filtered = signal.filtfilt(b, a, audio_normalized)
    print("High-pass filter applied")
else:
    audio_filtered = audio_normalized
    print("Cutoff frequency invalid")

# %%
# Visualize original vs filtered audio
fig, axes = plt.subplots(2, 1, figsize=(12, 8))

# Original
axes[0].plot(t[:sample_rate], audio_normalized[:sample_rate], 'b-', linewidth=0.5)
axes[0].set_title('Original Audio Signal (First 1 second)')
axes[0].set_xlabel('Time (s)')
axes[0].set_ylabel('Amplitude')
axes[0].grid(True, alpha=0.3)

# Filtered
axes[1].plot(t[:sample_rate], audio_filtered[:sample_rate], 'g-', linewidth=0.5)
axes[1].set_title('Filtered Audio Signal (High-pass, cutoff=100Hz)')
axes[1].set_xlabel('Time (s)')
axes[1].set_ylabel('Amplitude')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# %%
# Compute audio features
# RMS Energy
rms_energy = np.sqrt(np.mean(audio_filtered ** 2))

# Zero-Crossing Rate
zero_crossings = np.where(np.diff(np.signbit(audio_filtered)))[0]
zcr = len(zero_crossings) / len(audio_filtered)

# Spectral Centroid (frequency content)
freqs, pxx = signal.welch(audio_filtered, sample_rate, nperseg=512)
spectral_centroid = np.sum(freqs * pxx) / np.sum(pxx)

print(f"\nAudio Features:")
print(f"RMS Energy: {rms_energy:.4f}")
print(f"Zero-Crossing Rate: {zcr:.4f}")
print(f"Spectral Centroid: {spectral_centroid:.1f} Hz")

# %%
# Distress indicator calculation
# High energy + high zero-crossing rate indicates distress
distress_score = min(1.0, rms_energy * 0.6 + zcr * 0.4)

print(f"\nDistress Score: {distress_score:.3f}")
if distress_score > 0.7:
    print("⚠️ HIGH DISTRESS DETECTED")
elif distress_score > 0.5:
    print("⚠️ MODERATE DISTRESS DETECTED")
else:
    print("✓ Normal audio pattern")

# %%
# Frequency spectrum analysis
plt.figure(figsize=(12, 6))
plt.semilogy(freqs, pxx, 'b-', linewidth=1)
plt.axvline(x=spectral_centroid, color='r', linestyle='--', label=f'Centroid: {spectral_centroid:.0f} Hz')
plt.title('Power Spectral Density')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Power')
plt.xlim([0, 2000])
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# %%
# Chunk audio into windows
chunk_duration = 0.5  # 500ms chunks
chunk_size = int(chunk_duration * sample_rate)
chunks = [audio_filtered[i:i+chunk_size] for i in range(0, len(audio_filtered), chunk_size)]

print(f"\nAudio chunked into {len(chunks)} windows of {chunk_duration}s each")

# Analyze each chunk
chunk_features = []
for i, chunk in enumerate(chunks):
    if len(chunk) > 0:
        chunk_energy = np.sqrt(np.mean(chunk ** 2))
        chunk_features.append({
            'chunk': i,
            'energy': chunk_energy,
            'length': len(chunk)
        })

chunk_df = pd.DataFrame(chunk_features)
print("\nChunk Features Summary:")
print(chunk_df.describe())

# %%
print("\n" + "="*50)
print("AUDIO PREPROCESSING SUMMARY")
print("="*50)
print(f"Total duration: {duration}s at {sample_rate}Hz")
print(f"Filters applied: High-pass (100Hz cutoff)")
print(f"RMS Energy: {rms_energy:.4f}")
print(f"Distress Score: {distress_score:.3f}")
print(f"Chunks analyzed: {len(chunks)}")
