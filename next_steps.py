"""What a security team should do next, for each type of incident.

These are fixed lists. The model does not generate them, so the advice is the same every time.
They draw on public guidance from the UK's NCSC, CISA in the US and Ireland's Data
Protection Commission. A real team would replace them with its own procedures.
"""

NEXT_STEPS = {
    "hacking": [
        "Block the attacker's access: lock the affected accounts and take affected systems offline if needed.",
        "Reset passwords, sign out all open sessions and turn on two-step login.",
        "Keep the logs, then check what the attacker opened, changed or copied.",
        "Fix the way they got in before bringing systems back.",
    ],
    "malware": [
        "Disconnect the affected devices from the network, but don't wipe them yet.",
        "Check whether it has spread to other devices or shared folders.",
        "Keep a copy of the logs and any ransom note for the investigation.",
        "Rebuild the devices and restore from a backup made before the infection.",
    ],
    "social": [
        "Check the sender, the links and the context to confirm it's really phishing.",
        "Reset the person's password and sign out all their open sessions.",
        "If money or bank details were involved, call the bank straight away.",
        "Block the sender, and find out who else got the same message or call.",
        "Check the mailbox for new forwarding rules the attacker may have added.",
    ],
    "misuse": [
        "Tell HR and legal before speaking to the person.",
        "Limit or remove the person's access.",
        "Keep the access logs, and check what they opened, changed or shared.",
        "Check whether other people have more access than their job needs.",
    ],
    "physical": [
        "Lock or wipe the stolen device remotely, if possible.",
        "Reset the passwords that were saved or used on it.",
        "Report it to the police and keep any camera footage.",
        "Check whether the device was encrypted and what data was on it.",
    ],
    "error": [
        "Stop the exposure: recall the email, or close public access to the file.",
        "Ask anyone who received the data to delete it and confirm in writing.",
        "Work out exactly what was exposed, to whom and for how long.",
        "Change the process so the same mistake is harder to make again.",
    ],
}

# These apply to every incident, after the steps above.
ALWAYS = [
    "If personal data was involved, ask the data protection lead whether it must be reported. "
    "Under GDPR the limit is usually 72 hours from finding out.",
    "Write down what happened, what was done and when.",
]


def steps_for(incident_type):
    return NEXT_STEPS[incident_type] + ALWAYS
