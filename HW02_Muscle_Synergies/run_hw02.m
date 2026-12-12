% Run from this assignment folder, or open this file and run it in MATLAB.
root = fileparts(mfilename('fullpath'));
addpath(fullfile(root, 'src'));
analyze();
test_outputs();
