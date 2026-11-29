# Explicit static font paths in the Google Fonts repository. No guessed URLs.
FAMILIES = {
 'pacifico': ('Pacifico','Pacifico-Regular.ttf'),
 'greatvibes': ('GreatVibes','GreatVibes-Regular.ttf'),
 'allura': ('Allura','Allura-Regular.ttf'),
 'alexbrush': ('AlexBrush','AlexBrush-Regular.ttf'),
 'sacramento': ('Sacramento','Sacramento-Regular.ttf'),
 'poppins': ('Poppins','Poppins-Regular.ttf Poppins-Bold.ttf Poppins-Italic.ttf Poppins-BoldItalic.ttf'),
 'lato': ('Lato','Lato-Regular.ttf Lato-Bold.ttf Lato-Italic.ttf Lato-BoldItalic.ttf'),
 'lobster': ('Lobster','Lobster-Regular.ttf'),
 'parisienne': ('Parisienne','Parisienne-Regular.ttf'),
 'marckscript': ('MarckScript','MarckScript-Regular.ttf'),
 'crimsontext': ('CrimsonText','CrimsonText-Regular.ttf CrimsonText-Bold.ttf CrimsonText-Italic.ttf CrimsonText-BoldItalic.ttf'),
}
CATALOG = {}
for folder, (family, files) in FAMILIES.items():
    for filename in files.split():
        key = filename[:-4].replace('-', '').lower()
        CATALOG[key] = (folder, filename)
        if filename.endswith('-Regular.ttf'):
            CATALOG[family.lower()] = (folder, filename)
