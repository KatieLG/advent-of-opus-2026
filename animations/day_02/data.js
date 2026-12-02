// Derived from the solution: instruction counts per colour, the first few hops
// of the original program, and the greedy (part 2) order as colour segments.
window.DAY2 = {
  colors: ['r', 'o', 'y', 'g', 'b', 'v'],
  counts: [276, 278, 143, 0, 201, 178],
  // first hops of the program as written: [target colour index, distance]
  firstHops: [[0, 6], [2, 2], [2, 6], [0, 4]],
  part1: 3914,
  // greedy order: [colour index, entering hop distance (0 = none), number of 6-laps]
  greedy: [[0, 0, 276], [5, 5, 177], [4, 5, 200], [2, 4, 142], [1, 5, 277]],
  part2: 6451,
};
