import os
import PyInstaller.__main__

# Numele scriptului principal pe care vrei sa il transformi in .exe
script_name = "linkedin_automation_suite.py"

# Ruleaza PyInstaller cu argumentele dorite
PyInstaller.__main__.run([
    '--name=%s' % "LinkedInAutomationSuite",  # Numele executabilului final
    '--onefile',                              # Creeaza un singur fisier .exe
    '--windowed',                             # Ruleaza fara fereastra de consola in spate
    '--noconsole',                            # Alias pentru --windowed, pentru extra siguranta
    os.path.join('', script_name),            # Calea catre scriptul principal
])
