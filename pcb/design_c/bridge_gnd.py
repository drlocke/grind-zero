"""Connect GND pour islands to the main GND with a via each (route_board.bridge_gnd_islands), after via nudging and
track widening have shrunk the pours. Run with KiCad's Python; the KiCad DRC checks the result."""
import pcbnew

from route_board import BOARD_FILE, bridge_gnd_islands

b = pcbnew.LoadBoard(BOARD_FILE)
print("GND island bridges:", bridge_gnd_islands(b))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BOARD_FILE, b)
