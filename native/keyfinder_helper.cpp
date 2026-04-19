#include <keyfinder/keyfinder.h>
#include <iostream>
#include <vector>
#include <cstdio>

int main() {
    std::vector<float> samples;
    float buf[4096];
    size_t n;
    while ((n = fread(buf, sizeof(float), 4096, stdin)) > 0)
        samples.insert(samples.end(), buf, buf + n);

    KeyFinder::AudioData data;
    data.setFrameRate(44100);
    data.setChannels(1);
    data.addToSampleCount(samples.size());
    for (size_t i = 0; i < samples.size(); i++)
        data.setSample(i, samples[i]);

    KeyFinder::KeyFinder kf;
    KeyFinder::key_t key = kf.keyOfAudio(data);

    const char* names[] = {
        "A", "Am", "B", "Bm", "C", "Cm", "D", "Dm",
        "E", "Em", "F", "Fm", "G", "Gm", "Ab", "Abm",
        "Bb", "Bbm", "C#", "C#m", "Eb", "Ebm", "F#", "F#m",
        "silence"
    };
    std::cout << names[key] << std::endl;
    return 0;
}