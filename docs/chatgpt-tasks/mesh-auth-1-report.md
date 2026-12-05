# Mesh automatic action authorization

- Locate and pin require a named, non-group notification with no channel title. Channel questions can route to cards but cannot invoke navigation. Approval and radio-to-TAK lookups use exact case-insensitive names. Ambiguous TAK callsigns do not resolve. These are display-name checks. The setup guide advises team-channel AES, compatible signing policy and verified direct messages.
- All automatic packets, including follow-up route packets, share a process-local limit of six attempts per rolling ten minutes. The per-name cooldown also uses elapsed time.
- Offline debug and instrumentation APKs built. Twenty JVM tests passed. One emulator test drove the real responder entry point and verified both kinds of channel action were rejected before approval or reply handling.
- Live notification and direct-message delivery remain untested. Automatic approval review rejected granting notification-listener access on the emulator because it exposes notification content. The temporary simulator tunnel was removed and the previous APKs were restored.
