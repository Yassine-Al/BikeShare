"""Assembler les quatre clips mathématiques par copie H.264, sans réencodage."""
from fractions import Fraction
import hashlib
from pathlib import Path
import sys

import av

ROOT = Path(__file__).resolve().parents[1]
FILENAMES = ['01_linear_regression.mp4', '02_mean_squared_error.mp4',
             '03_gradient_descent.mp4', '04_model_convergence.mp4']


def assemble():
    folder = ROOT/'video/animations'
    destination = folder/'bikeshare_math_complete.mp4'
    paths = [folder/name for name in FILENAMES]
    if destination.exists():
        raise FileExistsError('Le clip combiné existe déjà ; le conserver ou le renommer avant de relancer.')
    digest_before = hashlib.sha256()
    with av.open(str(paths[0])) as first:
        template = first.streams.video[0]
        extra_data = template.codec_context.extradata
        time_base = template.time_base
        assert time_base == Fraction(1, 15360)
        with av.open(str(destination), mode='w') as output:
            target = output.add_stream_from_template(template)
            offset, total_frames = 0, 0
            for path in paths:
                with av.open(str(path)) as source:
                    stream = source.streams.video[0]
                    if ((stream.width, stream.height) != (1920, 1080)
                            or stream.average_rate != 30 or source.streams.audio
                            or stream.time_base != time_base or stream.codec_context.extradata != extra_data):
                        raise ValueError('Clips incompatibles avec une copie sans réencodage')
                    for packet in source.demux(stream):
                        if packet.dts is None:
                            continue
                        digest_before.update(bytes(packet))
                        packet.pts += offset
                        packet.dts += offset
                        packet.stream = target
                        output.mux(packet)
                    total_frames += stream.frames
                    offset += stream.frames*512
    digest_after = hashlib.sha256()
    with av.open(str(destination)) as combined:
        for packet in combined.demux(combined.streams.video[0]):
            if packet.dts is not None:
                digest_after.update(bytes(packet))
    if digest_before.digest() != digest_after.digest():
        raise ValueError('Les paquets compressés doivent être conservés exactement')
    print(f'{destination.name}: {total_frames} frames, {total_frames/30:.3f} s, '
          f'paquets H.264 identiques (SHA-256 {digest_after.hexdigest()})')


if __name__ == '__main__':
    assemble()
