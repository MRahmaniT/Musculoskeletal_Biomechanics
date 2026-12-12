function result = analyze(inputFile, resultDir, mode)
% Run the HW02 analyses with MATLAB's Statistics and Machine Learning Toolbox.
% Use mode "tables" to run the numerical analysis without graphics.
root = fileparts(fileparts(mfilename('fullpath')));
if nargin < 1 || isempty(inputFile), inputFile = fullfile(root, 'data', 'raw', 'P.mat'); end
if nargin < 2 || isempty(resultDir), resultDir = fullfile(root, 'results', 'course'); end
if nargin < 3, mode = "all"; end
assert(any(string(mode) == ["tables", "all"]), 'Pass mode tables or all.');
assert(exist('nnmf', 'file') == 2, 'The MATLAB Statistics and Machine Learning Toolbox is required.');

rngState = rng;
restoreRng = onCleanup(@() rng(rngState));
lowRank = warning('off', 'stats:nnmf:LowRank');
restoreWarning = onCleanup(@() warning(lowRank));
settings = struct('ranks', 2:7, 'repeats', 20, 'seed', 4052, 'maxIter', 2500, ...
    'tolFun', 1e-9, 'tolX', 1e-7, 'dominant', 0.30, 'active', 0.50, ...
    'minGlobal', 95, 'minChannel', 80, 'minCentered', 85, 'maxNextGain', 1, ...
    'similarWeight', 0.85, 'similarTime', 0.70, ...
    'phaseEdges', [0 12 31 50 62 75 87 100], ...
    'phases', ["LR", "MSt", "TSt", "PSw", "ISw", "MSw", "TSw"]);
settings.algorithms = ["mult", "als"];
options = statset('MaxIter', settings.maxIter, 'TolFun', settings.tolFun, ...
    'TolX', settings.tolX, 'Display', 'off', 'UseParallel', false);
data = load(inputFile, 'P');
assert(isfield(data, 'P') && isstruct(data.P) && numel(data.P) == 3 && ...
    all(isfield(data.P, {'Name', 'EMG'})), 'Expected three subjects in the P structure.');
assert(isequal(string({data.P.Name}), ["1", "2", "3"]), 'Unexpected IDs or subject order.');
assert(all(arrayfun(@(p) isstruct(p.EMG) && isscalar(p.EMG) && ...
    isfield(p.EMG, 'value'), data.P)), 'Expected P(i).EMG.value.');

tableDir = fullfile(resultDir, 'tables');
processedDir = fullfile(resultDir, 'processed');
if ~isfolder(tableDir), mkdir(tableDir); end
if ~isfolder(processedDir), mkdir(processedDir); end

groupSize = [3 6 2];
emptyFit = struct('W', {}, 'C', {}, 'vaf', {}, 'centeredVAF', {}, ...
    'channelVAF', {}, 'rms', {}, 'seed', {}, 'effectiveK', {});
groups = repmat(struct('runs', emptyFit, 'best', []), groupSize);
subjects = repmat(struct('id', 0, 'raw', [], 'emg', [], 'phase', []), 1, 3);
qc = zeros(3, 9);
corrections = zeros(0, 5);
for s = 1:3
    raw = data.P(s).EMG.value;
    validateattributes(raw, {'double'}, {'real', 'finite', 'size', [16 100]});
    emg = max(raw, 0);
    assert(all(sum(emg.^2, 2) > 0) && all(std(emg, 0, 2) > 0), 'Silent or constant channel.');
    phase = 0:size(raw, 2)-1;
    subjects(s) = struct('id', s, 'raw', raw, 'emg', emg, 'phase', phase);
    [muscle, sample] = find(raw < 0);
    idx = sub2ind(size(raw), muscle, sample);
    corrections = [corrections; [repmat(s, numel(idx), 1), muscle, sample, raw(idx), emg(idx)]]; %#ok<AGROW>
    qc(s, :) = [s, size(raw), min(raw, [], 'all'), max(raw, [], 'all'), ...
        numel(idx), nnz(raw == 0), sum((raw-emg).^2, 'all'), ...
        100 * (1-sum((emg-mean(emg, 2)).^2, 'all') / sum(emg.^2, 'all'))];
    for j = 1:numel(settings.ranks)
        k = settings.ranks(j);
        for run = 1:settings.repeats
            seed = settings.seed + 1000*s + 100*k + run;
            rng(seed, 'twister');
            w0 = rand(size(emg, 1), k) + 0.01;
            c0 = rand(k, size(emg, 2)) + 0.01;
            for a = 1:numel(settings.algorithms)
                groups(s,j,a).runs(run) = fitOne(emg, k, w0, c0, ...
                    settings.algorithms(a), options, seed);
            end
        end
        for a = 1:2
            [~, best] = max([groups(s,j,a).runs.vaf]);
            groups(s,j,a).best = best;
        end
        fprintf('P%d | k=%d | mult %.4f%% | als %.4f%%\n', s, k, ...
            bestFit(groups(s,j,1)).vaf, bestFit(groups(s,j,2)).vaf);
    end
end
writeNumbers(qc, {'Subject','Muscles','Samples','RawMin','RawMax','NegativeCount', ...
    'RawZeroCount','ClipSSE','ConstantBaselineVAF'}, fullfile(tableDir, 'input_validation.csv'));
writeNumbers(corrections, {'Subject','Channel','Sample','RawValue','UsedValue'}, ...
    fullfile(tableDir, 'input_corrections.csv'));

result = struct('settings', settings, 'subjects', subjects, 'groups', groups);
result = summarize(result, tableDir);
result.matlabRelease = version('-release');
result.inputSHA256 = fileHash(inputFile);
result.corrections = corrections;
save(fullfile(processedDir, 'synergy_analysis.mat'), 'result', '-v7');
exportReportValues(result, resultDir);
if string(mode) == "all"
    plot_results(result, resultDir);
end
end

function fit = fitOne(emg, k, w0, c0, algorithm, options, seed)
[w, c, rmsResidual] = nnmf(emg, k, 'algorithm', char(algorithm), ...
    'replicates', 1, 'w0', w0, 'h0', c0, 'options', options);
reconstruction = w*c;
peak = max(w, [], 1);
peak(peak == 0) = 1;
w = w ./ peak;
c = c .* peak';
% Stable labels by first peak location, then decreasing component energy.
[~, peakSample] = max(c, [], 2);
energy = vecnorm(w, 2, 1)' .* vecnorm(c, 2, 2);
[~, order] = sortrows([peakSample, -energy], [1 2]);
w = w(:, order);
c = c(order, :);
assert(norm(reconstruction-w*c, 'fro') <= 1e-11*norm(emg, 'fro'), ...
    'Normalization changed the reconstruction.');
assert(all(isfinite(w), 'all') && all(isfinite(c), 'all') && ...
    all(w >= 0, 'all') && all(c >= 0, 'all'), 'Invalid NNMF solution.');
sse = sum((emg-w*c).^2, 2);
channelVAF = 100*(1-sse ./ sum(emg.^2, 2));
vaf = 100*(1-sum(sse) / sum(emg.^2, 'all'));
centeredVAF = 100*(1-sum(sse) / sum((emg-mean(emg, 2)).^2, 'all'));
assert(abs(sqrt(sum(sse)/numel(emg))-rmsResidual) < 1e-10, 'NNMF RMS mismatch.');
fit = struct('W', w, 'C', c, 'vaf', vaf, 'centeredVAF', centeredVAF, ...
    'channelVAF', channelVAF, 'rms', rmsResidual, 'seed', seed, ...
    'effectiveK', nnz(energy > 1e-10*norm(emg, 'fro')));
end

function fit = bestFit(group)
fit = group.runs(group.best);
end

function result = summarize(result, tableDir)
settings = result.settings;
ranks = settings.ranks;
groups = result.groups;
records = cell(0, 18);
stabilityRows = cell(0, 13);
channelRows = cell(0, 5);
factorRows = cell(0, 10);
windowRows = cell(0, 9);
matchRows = cell(0, 11);
selectionRows = cell(0, 10);
runRows = NaN([size(groups), settings.repeats, 9]);
allRuns = cell([size(groups), settings.repeats, 14]);
globalVAF = zeros(3, 6);
minChannel = zeros(3, 6);
centered = zeros(3, 6);
winning = zeros(3, 6);
for s = 1:3
    for j = 1:numel(ranks)
        k = ranks(j);
        designs = groups(s,j,:);
        [globalVAF(s,j), winning(s,j)] = max(arrayfun(@(g) bestFit(g).vaf, designs));
        winner = bestFit(groups(s,j,winning(s,j)));
        minChannel(s,j) = min(winner.channelVAF);
        centered(s,j) = winner.centeredVAF;
        for a = 1:2
            algorithm = settings.algorithms(a);
            group = groups(s,j,a);
            best = bestFit(group);
            runs = group.runs;
            similarities = NaN(numel(runs), 3);
            reportStats = [];
            for run = 1:numel(runs)
                if run == group.best
                    continue
                end
                cmp = compareFits(best, runs(run), settings);
                similarities(run, :) = [mean(cmp(:,3)), mean(cmp(:,4)), ...
                    mean(cmp(:,5), 'omitnan')];
                for m = 1:size(cmp, 1)
                    stabilityRows(end+1,:) = {s,k,algorithm,group.best,run, ...
                        cmp(m,1),cmp(m,2),cmp(m,3),cmp(m,4),cmp(m,5), ...
                        cmp(m,6),cmp(m,7),cmp(m,8)}; %#ok<AGROW>
                end
                reportStats = [reportStats; cmp(:,3:5)]; %#ok<AGROW>
            end
            for run = 1:numel(runs)
                channel = min(runs(run).channelVAF);
                runRows(s,j,a,run,:) = [runs(run).seed, runs(run).vaf, ...
                    runs(run).centeredVAF, channel, runs(run).rms, ...
                    runs(run).effectiveK, similarities(run,:)]; %#ok<AGROW>
            end
            vafs = [runs.vaf];
            records(end+1,:) = {s,k,algorithm,group.best,best.vaf,mean(vafs),std(vafs), ...
                min(vafs),max(vafs),best.centeredVAF,min(best.channelVAF), ...
                mean(reportStats(:,1)),min(reportStats(:,1)), ...
                mean(reportStats(:,2)),min(reportStats(:,2)), ...
                mean(reportStats(:,3),'omitnan'),nnz([runs.effectiveK] < k),best.rms}; %#ok<AGROW>
            for chan = 1:numel(best.channelVAF)
                channelRows(end+1,:) = {s,k,algorithm,chan,best.channelVAF(chan)}; %#ok<AGROW>
            end
            for factor = 1:k
                [peak, at] = max(best.C(factor,:));
                active = best.C(factor,:) >= settings.active*peak & peak > 0;
                dominant = find(best.W(:,factor) >= settings.dominant);
                windows = findWindows(active);
                hits = unique(discretize(find(active)-1, settings.phaseEdges), 'stable');
                phases = strjoin(settings.phases(hits), ' ');
                windowsText = strjoin(compose('%d-%d', windows(:,1), windows(:,2)), ' ');
                [~, top] = sort(best.W(:,factor), 'descend');
                top = top(best.W(top,factor) > 0);
                top = top(1:min(3,numel(top)));
                topText = strjoin(compose('M%02d=%.2f', top, best.W(top,factor)), ' ');
                factorRows(end+1,:) = {s,k,algorithm,factor, ...
                    strjoin(compose('M%02d', dominant), ' '),topText,at-1, ...
                    windowsText,phases,nnz(active)}; %#ok<AGROW>
                for w = 1:size(windows,1)
                    start = windows(w,1);
                    stop = windows(w,2);
                    winHits = unique(discretize(start:stop, settings.phaseEdges), 'stable');
                    windowRows(end+1,:) = {s,k,algorithm,factor,w,start,stop, ...
                        stop-start+1,strjoin(settings.phases(winHits), ' ')}; %#ok<AGROW>
                end
            end
        end
    end
end

% The better fit across methods supplies the envelope. Keep the two methods
% identifiable throughout, and require a small next-rank gain for parsimony.
nextGain = [diff(globalVAF,1,2), NaN(3,1)];
meetsFit = globalVAF >= settings.minGlobal & minChannel >= settings.minChannel & ...
    centered >= settings.minCentered;
selected = zeros(1, 3);
for s = 1:3
    stableChoice = find(meetsFit(s,:) & nextGain(s,:) < settings.maxNextGain, 1);
    if isempty(stableChoice)
        stableChoice = find(meetsFit(s,:), 1);
    end
    if isempty(stableChoice)
        [~, stableChoice] = max(globalVAF(s,:));
    end
    selected(s) = stableChoice;
    for j = 1:numel(ranks)
        selectionRows(end+1,:) = {s,ranks(j),settings.algorithms(winning(s,j)), ...
            globalVAF(s,j),minChannel(s,j),centered(s,j),nextGain(s,j), ...
            meetsFit(s,j),nextGain(s,j)<settings.maxNextGain,j==selected(s)}; %#ok<AGROW>
    end
end
% Contrast algorithms at equal rank. Compare people at their own ranks and
% again at the largest selected rank, using the same solver within each check.
for s = 1:3
    for j = 1:numel(ranks)
        matchRows = addMatches(matchRows, "Mult_vs_ALS", s, s, ranks(j), ranks(j), ...
            bestFit(groups(s,j,1)), bestFit(groups(s,j,2)), settings);
    end
end
common = max(selected);
for pair = nchoosek(1:3,2)'
    s = pair(1);
    t = pair(2);
    j = selected(s);
    h = selected(t);
    matchRows = addMatches(matchRows, "Selected", s,t,ranks(j),ranks(h), ...
        bestFit(groups(s,j,winning(s,j))), bestFit(groups(t,h,winning(t,h))), settings);
    for a = 1:2
        matchRows = addMatches(matchRows, "Common_" + settings.algorithms(a), ...
            s,t,ranks(common),ranks(common),bestFit(groups(s,common,a)), ...
            bestFit(groups(t,common,a)), settings);
    end
end

writeCells(records, {'Subject','K','Algorithm','BestRun','BestVAF','MeanVAF','SDVAF', ...
    'MinVAF','MaxVAF','CenteredVAF','MinChannelVAF','MeanWCos','MinWCos','MeanCCos', ...
    'MinCCos','MeanCPearson','CollapsedRuns','RMS'}, fullfile(tableDir, 'vaf_and_stability.csv'));
writeCells(channelRows, {'Subject','K','Algorithm','Channel','VAF'}, fullfile(tableDir, 'channel_vaf.csv'));
writeCells(factorRows, {'Subject','K','Algorithm','Synergy','DominantChannels','TopWeights', ...
    'PeakPct','ActiveWindowsPct','NominalPhases','ActiveSamples'}, fullfile(tableDir, 'factor_summary.csv'));
writeCells(windowRows, {'Subject','K','Algorithm','Synergy','Window','StartPct','EndPct', ...
    'ActiveSamples','NominalPhases'}, fullfile(tableDir, 'active_windows.csv'));
writeCells(stabilityRows, {'Subject','K','Algorithm','BestRun','Run','ReferenceSynergy', ...
    'RunSynergy','WeightCosine','TimeCosine','TimePearson','PeakShiftPct', ...
    'DominantJaccard','ActiveJaccard'}, fullfile(tableDir, 'restart_matches.csv'));
writeCells(selectionRows, {'Subject','K','Algorithm','GlobalVAF','MinChannelVAF','CenteredVAF', ...
    'NextGainPp','MeetsFit','MeetsNextGain','Selected'}, fullfile(tableDir, 'rank_selection.csv'));
writeCells(matchRows, {'Comparison','SubjectA','SubjectB','KA','KB','SynergyA','SynergyB', ...
    'WeightCosine','TimeCosine','TimePearson','PeakShiftPct'}, fullfile(tableDir, 'similarity_matches.csv'));
for s = 1:3
    for j = 1:numel(ranks)
        for a = 1:2
            for run = 1:settings.repeats
                first = {s,ranks(j),settings.algorithms(a),run,run==groups(s,j,a).best};
                allRuns(s,j,a,run,:) = [first, num2cell(reshape(runRows(s,j,a,run,:),1,[]))]; %#ok<AGROW>
            end
        end
    end
end
writeCells(reshape(allRuns,[],size(allRuns,5)), {'Subject','K','Algorithm','Run','IsBest', ...
    'Seed','VAF','CenteredVAF','MinChannelVAF','RMS','EffectiveK','MeanWCos','MeanCCos', ...
    'MeanCPearson'}, fullfile(tableDir, 'restart_runs.csv'));

result.bestVAF = globalVAF;
result.winning = winning;
result.selected = selected;
result.selection = selectionRows;
result.summary = records;
result.factors = factorRows;
result.matching = matchRows;
result.runMetrics = runRows;

for s = 1:3
    path = fullfile(tableDir, sprintf('P%d',s));
    if ~isfolder(path), mkdir(path); end
    for j = 1:numel(ranks)
        for a = 1:2
            f = bestFit(groups(s,j,a));
            tag = sprintf('%s_k%d', settings.algorithms(a), ranks(j));
            wNames = cellstr(compose('S%d', 1:ranks(j)));
            cn = cellstr(compose('M%02d', 1:16));
            writetable(array2table([(1:16)', f.W], 'VariableNames', [{'Channel'}, wNames]), ...
                fullfile(path, string(tag) + "_W.csv"));
            writetable(array2table([result.subjects(s).phase', f.C'], ...
                'VariableNames', [{'CyclePct'}, wNames]), fullfile(path, string(tag) + "_C.csv"));
            writetable(array2table([result.subjects(s).phase', (f.W*f.C)'], ...
                'VariableNames', [{'CyclePct'}, cn]), fullfile(path, string(tag) + "_reconstruction.csv"));
        end
    end
end
end

function cmp = compareFits(x, y, settings)
w = cosineRows(x.W', y.W');
c = cosineRows(x.C, y.C);
% matchpairs minimizes total cost. A penalty of 2 enforces a maximum-cardinality
% assignment, even when a pair's weight cosine is zero.
pairs = sortrows(matchpairs(1-w, 2));
unmatchedX = setdiff((1:size(w,1))', pairs(:,1));
unmatchedY = setdiff((1:size(w,2))', pairs(:,2));
cmp = NaN(size(pairs,1)+numel(unmatchedX)+numel(unmatchedY),8);
cmp(:,1:2) = [pairs; unmatchedX, zeros(size(unmatchedX)); zeros(size(unmatchedY)), unmatchedY];
for i = 1:size(pairs,1)
    j = pairs(i,1);
    k = pairs(i,2);
    sx = x.C(j,:);
    sy = y.C(k,:);
    pearson = cosineRows(sx-mean(sx), sy-mean(sy));
    if std(sx) < 1e-12 || std(sy) < 1e-12, pearson = NaN; end
    [px, ix] = max(sx);
    [py, iy] = max(sy);
    cmp(i,3:8) = [w(j,k),c(j,k),pearson,iy-ix, ...
        jaccardScore(x.W(:,j)>=settings.dominant, y.W(:,k)>=settings.dominant), ...
        jaccardScore(sx>=settings.active*px & px>0, sy>=settings.active*py & py>0)];
end
end

function q = cosineRows(x, y)
xn = max(vecnorm(x,2,2),eps);
yn = max(vecnorm(y,2,2),eps);
q = max(-1, min(1, (x./xn)*(y./yn)'));
end

function q = jaccardScore(x, y)
q = nnz(x&y)/max(nnz(x|y),1);
end

function windows = findWindows(active)
edge = diff([false,active,false]);
windows = [find(edge==1)'-1, find(edge==-1)'-2];
end

function rows = addMatches(rows, mode, a, b, ka, kb, x, y, settings)
cmp = compareFits(x,y,settings);
for i = 1:size(cmp,1)
    rows(end+1,:) = [{mode,a,b,ka,kb}, num2cell(cmp(i,1:6))]; %#ok<AGROW>
end
end

function writeCells(values, names, file)
writetable(cell2table(values, 'VariableNames', names), file);
end

function writeNumbers(values, names, file)
writetable(array2table(values, 'VariableNames', names), file);
end

function sha = fileHash(filename)
if usejava('jvm')
    f = fopen(filename, 'rb');
    assert(f >= 0, 'Could not open input for SHA-256.');
    closeFile = onCleanup(@() fclose(f));
    bytes = fread(f, Inf, '*uint8');
    md = java.security.MessageDigest.getInstance('SHA-256');
    md.update(typecast(bytes, 'int8'));
    sha = lower(reshape(dec2hex(typecast(md.digest(), 'uint8'), 2).', 1, []));
else
    quote = char(39);
    escaped = strrep(char(filename), quote, [quote char(34) quote char(34) quote]);
    [status, response] = system(['shasum -a 256 ' quote escaped quote]);
    assert(status == 0, 'Could not compute the input SHA-256.');
    sha = regexp(response, '^[0-9a-f]{64}', 'match', 'once');
end
assert(numel(sha)==64, 'Invalid SHA-256.');
end
