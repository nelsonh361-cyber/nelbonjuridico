"""Lee páginas escaneadas: con el OCR de Windows en esta PC o con Tesseract en el servidor. No usa internet."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf

GUION = r'''
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]|Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]|Out-Null
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]|Out-Null
[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]|Out-Null
$m=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Wait-Op($op,$t){$k=$m.MakeGenericMethod($t).Invoke($null,@($op));$k.Wait()|Out-Null;$k.Result}
$e=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage((New-Object Windows.Globalization.Language 'es-ES'))
if($e -eq $null){throw 'Windows no tiene instalado el reconocimiento de texto en español'}
Get-ChildItem $env:OCR_CARPETA -Filter *.png|%{
 $f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($_.FullName)) ([Windows.Storage.StorageFile])
 $s=Wait-Op ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
 $d=Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
 $b=Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
 $r=Wait-Op ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
 $s.Dispose()
 [IO.File]::WriteAllText(($_.FullName -replace 'png$','txt'),(($r.Lines|%{$_.Text}) -join "`n"),(New-Object Text.UTF8Encoding $false))
}
'''


def _windows(carpeta):
    subprocess.run(
        ['powershell', '-NoProfile', '-NonInteractive', '-Command', GUION],
        env={**os.environ, 'OCR_CARPETA': str(Path(carpeta).resolve())}, capture_output=True, timeout=600,
        creationflags=subprocess.CREATE_NO_WINDOW, check=False)


def _tesseract(carpeta):
    for imagen in sorted(Path(carpeta).glob('*.png')):
        r = subprocess.run(['tesseract', str(imagen), 'stdout', '-l', 'spa'], capture_output=True, timeout=120, check=False)
        if r.returncode == 0:
            imagen.with_suffix('.txt').write_text(r.stdout.decode('utf8', 'replace'), 'utf8')


def leer_paginas(pdf, numeros, cache=None):
    """{número de página (desde 0): texto}. Guarda lo leído en `cache` para no repetirlo."""
    guardado = {}
    if cache and Path(cache).is_file():
        guardado = {int(k): v for k, v in json.loads(Path(cache).read_text('utf8')).items()}
    faltan = [n for n in numeros if n not in guardado]
    with pymupdf.open(pdf) as doc:
        for i in range(0, len(faltan), 20):
            with tempfile.TemporaryDirectory() as carpeta:
                for n in faltan[i:i + 20]:
                    doc[n].get_pixmap(dpi=max(36, min(190, int(190 * 1200 / max(1, *doc[n].rect[2:])))), colorspace=pymupdf.csGRAY).save(f'{carpeta}/{n:05}.png')
                if sys.platform == 'win32':
                    _windows(carpeta)
                else:
                    _tesseract(carpeta)
                for n in faltan[i:i + 20]:
                    salida = Path(carpeta, f'{n:05}.txt')
                    if not salida.is_file():
                        raise RuntimeError(f'No se pudo leer la página {n + 1} escaneada')
                    guardado[n] = salida.read_text('utf8')
            if cache:
                Path(cache).parent.mkdir(parents=True, exist_ok=True)
                Path(cache).write_text(json.dumps(guardado, ensure_ascii=False), 'utf8')
    return {n: guardado[n] for n in numeros}
