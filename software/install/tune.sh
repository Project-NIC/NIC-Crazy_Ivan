#!/bin/sh
# Baťa's cores and Mamka's port, set at every boot by bata-tune.service, after her port has its
# address and before the Mamka link starts.
ADDRESS=172.31.255.1             # Baťa's on her port, stp.BATA_ADDRESS
CORE=7                           # her interrupt, the link and the reader
status=0

# her port: the interface that carries Baťa's address, whichever of the two it is
IF=$(ip -o -4 addr show | awk -v a="$ADDRESS/" 'index($4, a) == 1 {print $2; exit}')
if [ -z "$IF" ]; then
    echo "no interface carries $ADDRESS" >&2
    exit 1
fi
NET=/sys/class/net/$IF

# the kernel's software coalescing, which r8169 switches on, off; the RTL8125B's own the
# driver turns off at start
echo 0 > "$NET/gro_flush_timeout" || status=1
echo 0 > "$NET/napi_defer_hard_irqs" || status=1

# her interrupts on cpu7
IRQS=$(ls "$NET/device/msi_irqs" 2>/dev/null || cat "$NET/device/irq")
for irq in $IRQS; do
    echo "$CORE" > "/proc/irq/$irq/smp_affinity_list" || status=1
done

# ASPM off on her link, the substates first
for s in l1_2_aspm l1_1_aspm l1_aspm l0s_aspm; do
    if [ -w "$NET/device/link/$s" ]; then
        echo 0 > "$NET/device/link/$s" || status=1
    fi
done

# the input core waits in WFI: its deep idle state off
echo 1 > "/sys/devices/system/cpu/cpu$CORE/cpuidle/state1/disable" || status=1

echo "$IF: coalescing off, interrupts $IRQS on cpu$CORE, ASPM off; cpu$CORE's deep idle off"
exit $status
