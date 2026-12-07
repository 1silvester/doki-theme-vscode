import argparse
import json
import zipfile
from pathlib import Path
repo = Path(__file__).resolve().parent.parent
version = '0.1.1'
parser = argparse.ArgumentParser(description='Build a portable VSIX for the Spike theme and its artwork.')
parser.add_argument('--output', type=Path, default=repo / 'out' / f'doki-cowboy-bebop-{version}.vsix')
output = parser.parse_args().output
source = json.loads((repo / 'package.json').read_text(encoding='utf-8'))
theme = next(theme for theme in source['contributes']['themes'] if theme['id'] == 'doki-theme.cowboy-bebop.spike')
manifest = {
    'name': 'doki-cowboy-bebop',
    'displayName': 'Doki Theme: Cowboy Bebop',
    'description': 'Spike Spiegel color theme and artwork for VS Code.',
    'publisher': 'local-themes',
    'version': version,
    'engines': source['engines'],
    'categories': ['Themes'],
    'contributes': {'themes': [theme]},
}
vsix_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="doki-cowboy-bebop" Version="{version}" Publisher="local-themes"/>
    <DisplayName>Doki Theme: Cowboy Bebop</DisplayName>
    <Description>Spike Spiegel color theme and artwork for VS Code.</Description>
    <Categories>Themes</Categories>
    <Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="{manifest['engines']['vscode']}"/></Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>'''
content_types = '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".png" ContentType="image/png"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
</Types>'''
output.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
    archive.writestr('extension.vsixmanifest', vsix_manifest)
    archive.writestr('[Content_Types].xml', content_types)
    archive.writestr('extension/package.json', json.dumps(manifest, indent=2))
    theme_path = Path(theme['path'])
    archive.write(repo / theme_path, f'extension/{theme_path.as_posix()}')
    for name in ('spike-sticker.png', 'spike-wallpaper.png', 'spike-background.png'):
        artwork_path = Path('assets/themes/cowboy-bebop') / name
        archive.write(repo / artwork_path, f'extension/{artwork_path.as_posix()}')
print(output)
