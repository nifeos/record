# Focus, cashed: two terminals and one keyboard

*Name: provisional.*

An appendix to [`notes/compositor.md`](../compositor.md), which states the conclusion.

The claim that a terminal is a client of this compositor was cashed on 2026-07-30 (milestone 29 (a
display terminal) and its text increment, notes/glyphs.md). The routing is now visible in the
picture rather than only at the endpoint.
`focus_routes_a_keystroke_to_one_terminals_grid_and_not_its_neighbors` puts two display terminals
side by side and types `A` at the focused one, presses TAB and types `B` at the next. The kernel
compares every pixel of the composed screen against the two VT engines it ran itself. A keystroke
delivered to the wrong client is a wrong picture. Two more things hold here:

- The producing side of "who may deliver input" got a real driver. `components/src/keyboard_driver.rs` is a confined
  virtio-input driver holding the ring's mapping and the doorbell, and nothing else. It holds no
  client endpoint and cannot name a client, so it cannot influence focus; and the doorbell it rings
  carries nothing, so the ring's mapping really is the whole of its power to type.
- A terminal rings `COMMIT` after it paints a key, as it does after output. The compositor calls no
  client, so a client may ring the doorbell at any moment. The commit that delivers a key does not
  wait for the client to take it, so the frame that delivers a key is not the frame that shows it.
