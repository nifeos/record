# P1 and P2: before and after the first release

An appendix to [the milestone](../1323-jh7110-pci-express-outside-review.md), whose item form,
effort scale and doors this follows. Items 1 to 3 are in the milestone itself.

## P1: before 0.1.0

4. The errors depart from §329 (one error convention for the library crates) in three places.
   - `Failure` in `src/bring_up.rs` lacks the `Error` suffix of rule 10, the `Display` and
     `core::error::Error` implementations of rule 2, and the `#[non_exhaustive]` of rule 4.
   - `outbound_window` and `memory_base_and_limit` answer `Option` for three causes each, where
     rule 1 allows `Option` only for an absence with one cause.
   - `root_port::configure` returns its refusals inside a type shaped as a success. This part is
     the design fork under "Open decisions" in
     [the milestone](../1323-jh7110-pci-express-outside-review.md#open-decisions).

   A caller's `?` cannot work, and a refusal can pass for a success. Fix: the first two parts are
   mechanical; the third waits for the ruling. M. One-way at publish.

5. `configure` closes the prefetchable window with `PREFETCH_CLOSED`, while `bring_up` maps outbound
   entry 2 over `Port::prefetch_memory`. After it sets `PREFETCH_WINDOW_64_BIT`, it never writes
   the upper prefetch words at `0x28` and `0x2c`. Neither list of limits mentions this. A device
   whose BAR sits in the prefetchable range is out of reach. Fix: forward the prefetchable range,
   or state the closed window as a limit and write the upper words. S. Two-way.

6. The manifest has no `readme`, `keywords` or `categories`, which the other two JH7110 crates
   carry, so the crate's page on crates.io shows less. Fix: add them, `no-std::no-alloc` among the
   categories. XS. Two-way.

7. Names for the release names round, against [the naming rules](../../naming.md):
   - register offsets without `_REGISTER`: `GENERAL_SETTINGS`, `ID_CLASS_AND_REVISION`,
     `MISCELLANEOUS`, `WINDOW_CAPABILITIES`, `MESSAGE_RECEPTION`, and the offsets of the glue, the
     physical layer and the GPIO block;
   - `ROOT_PORT_BAR0` and `ROOT_PORT_BAR1` use an acronym, and `ID` wants spelling out;
   - `LEGACY_INTERRUPTS` is a mask of several bits without `_MASK`;
   - `MESSAGE_SIGNALED_INTERRUPT_BUS_ADDRESS` names an offset as an address.

   Fix: bring the list to the names round at the first publish (step 16 of
   [the crate move](../../../notes/crate-move.md)). S. One-way at publish.

8. `#[non_exhaustive]` and public fields for `Port`, `Window`, `BroughtUp`, `Configured`, `Failure`
   and `Block` need a ruling at step 16. So does whether to seal the `Registers` trait, to which a
   new method breaks every implementor. S. One-way at publish.

## P2: may follow 0.1.0

9. Types of `pci_configuration_space`, at 0.x, appear in the public interface: `LOCATION`, the
   `Register` constants and the bound of `configure`. Under §329 rule 3 that blocks 1.0. Fix:
   revisit at 1.0.

10. The first full mutation run is red with 11 survivors, all equivalent:
    partsfoundry/jh7110_pci_express#2 (the full mutation run is red). Fix: list them as exempt, as
    partsfoundry/jh7110_pci_express#3 (list the first mutation run's equivalent survivors) does, so
    the next full run is green. XS.
