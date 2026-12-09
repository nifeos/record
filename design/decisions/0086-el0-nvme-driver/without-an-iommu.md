# §86: a userspace DMA driver on a machine without an IOMMU

Ruled 2026-12-09 (UTC). An appendix to
[§86](../0086-el0-nvme-driver.md#without-an-iommu-the-same-terms-for-every-userspace-dma-driver).

Every userspace DMA driver (the GMAC on the JH7110, e1000e, NVMe and any later one) gets the terms
that [door 4 of the USB mass-storage milestone](../../roadmap/0859-usb-mass-storage/doors.md)
rules for the USB host server, on a machine without an IOMMU:

- The kernel refuses to start the driver by default.
- The driver runs only when the board has a bench-proof constant in the kernel and an opt-in that
  only the machine's owner sets. The distribution and the card writer never set it.
- When the driver runs, it logs that the device is unconfined.

Prior art. FreeBSD's bhyve refuses PCI passthrough without VT-d or AMD-Vi. As a Linux cross-check,
VFIO's `enable_unsafe_noiommu_mode` is opt-in and taints the kernel.

Consequence: JH7110 boards have no network out of the box. A bench boot script sets the opt-in.
