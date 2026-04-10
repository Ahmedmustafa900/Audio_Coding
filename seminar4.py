import sound
import scipy.io.wavfile as wav
import numpy as np
import scipy.signal as sig
import matplotlib.pyplot as plt

fs, x = wav.read("A_file.wav")

try:
    if x.shape[1] == 2:
        left = x[:, 0]
        right = x[:, 1]
except:
    # print('Wavefile is already mono')
    a = 1

song = left
# sound.sound(song,fs)

################################ FROM SEMINAR 3 ################################
bf = np.array([0.3235, 0.2665, 0.2940, 0.2655, 0.3235])
af = 1

samples_fir = sig.lfilter(bf, af, left)

unit = np.zeros(320000)
unit[0::4] = 1
sdu = samples_fir * unit
sdzrm = sdu[0:320000:4]

unit_us = np.zeros(320000)
unit_us[0:320000:4] = sdzrm

upsample = sig.lfilter(bf, af, unit_us)

################################################################################

Smag, Sph = sig.freqz(song)
plt.figure(1)
plt.subplot(231)
plt.title('Frequency responce of original sound')
plt.plot(Smag, 20 * np.log10(abs(Sph)))

song1 = song[0:320000:4]
song2 = song[1:320000:4]  # making 4 chunks of original signal
song3 = song[2:320000:4]
song4 = song[3:320000:4]
# sound.sound(song1,fs/4)

Rfilter = sig.remez(32, [0, 0.15, 0.25, 0.5], [1, 0],
                    [1, 100])  # no. of coeff. , [start band, passband, Tband, STband], [Magnitudes of bands], weights

l = 50
impulse = np.repeat(0., l);
impulse[0] = 1.
x = np.arange(0, l)
response = sig.lfilter(Rfilter, 1, impulse)

plt.subplot(232)
plt.title('Impulse responce of Remez Filter')
plt.stem(x, response)

Fmag, Fph = sig.freqz(Rfilter)
plt.subplot(233)
plt.title('Frequency response of Remez Filter')
plt.plot(Fmag, 20 * np.log10(abs(Fph)))

R1 = Rfilter[0:32:4]
R2 = Rfilter[1:32:4]  # making chunks of filter
R3 = Rfilter[2:32:4]
R4 = Rfilter[3:32:4]

D_song = sig.lfilter(R1, 1, song1) + sig.lfilter(R2, 1, song2) + sig.lfilter(R3, 1, song3) + sig.lfilter(R4, 1, song4)
# (b_coeff, a_coeff. , data)
# appending and addition are different, here we do ADDITION
# sound.sound(D_song,fs/4)


DSmag, DSph = sig.freqz(D_song)
plt.subplot(234)
plt.title('Frequency response of downsampled signal')
plt.plot(DSmag, 20 * np.log10(abs(DSph)))

U_song1 = sig.lfilter(R1, 1, D_song)
U_song2 = sig.lfilter(R2, 1, D_song)  # passing Dsampled signal with chunks of filters
U_song3 = sig.lfilter(R3, 1, D_song)
U_song4 = sig.lfilter(R4, 1, D_song)

U_song = np.zeros(320000)
U_song[0:320000:4] = U_song1
U_song[1:320000:4] = U_song2  # putting all the 80k data values from different filters
U_song[2:320000:4] = U_song3  # into a single 320000 empty zeros array
U_song[3:320000:4] = U_song4

USmag, USph = sig.freqz(U_song)
plt.subplot(235)
plt.title('Frequency response of Upsampled signal')
plt.plot(USmag, 20 * np.log10(abs(USph)))

Umag3, Uph3 = sig.freqz(upsample)
plt.subplot(236)
plt.title('response of Upsampled signal of HW 3')
plt.plot(Umag3, 20 * np.log10(abs(Uph3)))
plt.show()

sound.sound(D_song, fs)
# sound.sound(upsample,fs