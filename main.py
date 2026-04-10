import numpy as np
from scipy import io, signal
#import functions
import matplotlib.pyplot as plt
import freqz
from numpy import reshape

def signalToPolyphase(signal, N):
    
    signalMat =  np.zeros((N, signal.shape[0]/N ), np.float32)
    for i in range(N):       
        for j in range(int(signal.shape[0]/N)):
            signalMat[i, j] = signal[i+j*N]

    return signalMat

def main():
    #read the file
    fs, speech = io.wavfile.read("../speech8kHz.wav")
    
    N = 4
    #Upsample speech
    speechUp = functions.upsample(speech, N)
    
    FIR = np.array([0.3235,0.2665, 0.2940,0.2655, 0.3235])  #Impulse response of the FIR filters
    H0FIR3 = np.array([0.3235, 0.3235])             #Impulse response of the downsampled polyphase filters
    H1FIR3 = np.array([0.2665])
    H2FIR3 = np.array([0.2940])
    H3FIR3 = np.array([0.2655])
    
    y1 = signal.lfilter(H0FIR3,[1], speechUp)
    y2 = signal.lfilter(H1FIR3,[1], speechUp)
    y3 = signal.lfilter(H2FIR3,[1], speechUp)
    y4 = signal.lfilter(H3FIR3,[1], speechUp)
#     functions.sound((y1+y2+y3+y4).astype(np.int16), fs*4)    
#     speechPoly = signalToPolyphase(speech, N)
#     
#     speechUpPoly = np.zeros((speechPoly.shape[0], speechPoly.shape[1]*N), np.float)
#     for i in range(N):
#         speechUpPoly[i,:] = functions.upsample(speechPoly[i,:], N)
        
    
    #Design 32 coefficients FIR filter
    n = 32 
    F = [0, 0.5/3-0.1,0.5/3,0.5]    # Desired cutoff frequency, Hz
    A = [1.0, 0.0]
    W = [1, 200]
    trans_width = 250
    taps = signal.remez(n, F, A, weight=W)
    tapsfreq = signal.freqz(taps, [1])
    
    plt.figure(1)
    plt.subplot(211)
    plt.plot(tapsfreq[0], 20 * np.log10(abs(tapsfreq[1])))
    plt.xlabel('Frequency(Hz)')
    plt.ylabel('Magnitude(dB)')
    plt.title('Frequency response')
    plt.subplot(212)
    plt.plot(taps)
    plt.title('Impulse response')   
    plt.show()
    
    tapsPoly = signalToPolyphase(taps, N)
    print ("taps")
    
    
    Y1 = signal.lfilter(tapsPoly[:,0], [1], speechUp)
    Y2 = signal.lfilter(tapsPoly[:,1], [1], speechUp)
    Y3 = signal.lfilter(tapsPoly[:,2], [1], speechUp)
    Y4 = signal.lfilter(tapsPoly[:,3], [1], speechUp)
    
    functions.sound((Y1+Y2+Y3+Y4).astype(np.int16), fs*4)
    x = signal.lfilter(taps, [1], speechUp)
    functions.sound(x.astype(np.int16), fs*4)
    
    w1,h1 = signal.freqz(Y1+Y2+Y3+Y4)
    plt.figure(2)
    plt.subplot(211)
    plt.plot(w1, 10*np.log10(np.abs(h1)))
    w2,h2 = signal.freqz(x)
    plt.subplot(212)
    plt.plot(w2, 10*np.log10(np.abs(h2)))
    plt.show()

if __name__ == '__main__':
    main()