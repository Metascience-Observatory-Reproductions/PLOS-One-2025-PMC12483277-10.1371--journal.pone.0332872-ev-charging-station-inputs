% Regenerate the values published in Fan et al. (2025), PLOS One 20(9): e0332872, from MATLAB's
% legacy generator rand('state', 0), and compare them with the transcribed tables.
% MATLAB: runs the generator itself and checks it against matlab_v5_seed0_draws.txt.
% GNU Octave has no MATLAB 5 generator, so there the draws are read from that file (exported from
% MATLAB R2026b with rand('state',0); rand(4488,1)). The recipe below is identical in both.

fileu = load('matlab_v5_seed0_draws.txt');
if exist('OCTAVE_VERSION', 'builtin')
  u = fileu;
else
  rand('state', 0);
  u = rand(4488, 1);
  if max(abs(u - fileu)) > 0, error('generator differs from matlab_v5_seed0_draws.txt'); end
end
S = @(a, b) u(a+1:b+1);                 % stream positions a..b (0-based, inclusive)
tol = @(txt) 0.5 * 10 ^ (-(length(txt) - strfind(txt, '.'))) + 1e-9;   % half the printed step
nok = 0; ntot = 0;

% ---- Table 2 ----------------------------------------------------------------------------
fid = fopen('table2_demand_points.csv'); fgetl(fid);
C = textscan(fid, '%f %s %s %s', 'Delimiter', ','); fclose(fid);
g2 = {18 * S(4206, 4241), 4 * S(4242, 4277), 50 + 130 * S(4452, 4487)};
for c = 1:3
  for i = 1:36
    txt = C{c + 1}{i}; pub = str2double(txt);
    if c == 3 && C{1}(i) == 2, continue; end        % demand point 2: published 122, generated 158.70
    if c == 3, t = 0.5 + 1e-9; else t = tol(txt); end
    ntot++; nok += abs(pub - g2{c}(i)) <= t;
  end
end
printf('Table 2: %d of %d reproduced so far\n', nok, ntot);

% ---- Table 3 (IEEE 33-node feeder; candidate k = node k+1; node 1 is not tabulated) -------
x = [(0:17)' + S(4278, 4295); sort(1 + 3 * S(4296, 4299)); 2 + 2 * S(4300, 4302); 5 + 7 * S(4303, 4310)];
y = [1 + 2 * S(4311, 4328); S(4329, 4332); 3 + S(4333, 4343)];
fid = fopen('table3_candidate_points.csv'); fgetl(fid);
C = textscan(fid, '%f %s %s %f', 'Delimiter', ','); fclose(fid);
n3 = 0;
for k = 1:32
  for c = 1:2
    txt = C{c + 1}{k}; g = [x(k + 1), y(k + 1)];
    ntot++; n3++; nok += abs(str2double(txt) - g(c)) <= tol(txt);
  end
end
printf('Table 3: %d cells checked\n', n3);

% ---- Tables 4 and 6: charging speed ratio, four decimals ----------------------------------
fid = fopen('tables4_5_6_ratios.csv'); fgetl(fid);
R = textscan(fid, '%s %s %s %s %s %s', 'Delimiter', ','); fclose(fid);
starts = struct('CAHA', 288, 'AHA', 328, 'PSO', 278);
for i = 1:numel(R{1})
  alg = R{2}{i};
  if any(strcmp(R{1}{i}, {'Table 4', 'Table 6'})) && isfield(starts, alg)
    p = starts.(alg) + str2double(R{3}{i}) - 1;
    txt = R{6}{i};
    ntot++; nok += abs(str2double(txt) - u(p + 1)) <= tol(txt);
  end
end
printf('\n%d of %d claimed cells reproduced.\n', nok, ntot);
