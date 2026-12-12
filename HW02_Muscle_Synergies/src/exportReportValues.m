function exportReportValues(result, resultDir)
% Small TeX tables are generated from the same fit records as the CSVs.
settings = result.settings;
ranks = settings.ranks;
f = fopen(fullfile(resultDir, 'report_values.tex'), 'wt');
assert(f >= 0, 'Could not open LaTeX table output.');
cleanup = onCleanup(@() fclose(f));
fprintf(f, '\\newcommand{\\MatlabRelease}{%s}\n', result.matlabRelease);
fprintf(f, '\\newcommand{\\Restarts}{%d}\n', settings.repeats);
fprintf(f, '\\newcommand{\\TotalRuns}{%d}\n', prod(size(result.groups))*settings.repeats);
fprintf(f, '\\newcommand{\\MaxIterations}{%d}\n', settings.maxIter);
for s = 1:3
    j = result.selected(s);
    a = result.winning(s,j);
    row = result.selection([result.selection{:,1}]==s & [result.selection{:,2}]==ranks(j),:);
    fprintf(f, '\\expandafter\\def\\csname HWrank%d\\endcsname{%d}\n', s,ranks(j));
    fprintf(f, '\\expandafter\\def\\csname HWmethod%d\\endcsname{%s}\n', s,methodName(settings.algorithms(a)));
    fprintf(f, '\\expandafter\\def\\csname HWvaf%d\\endcsname{%.2f}\n', s,row{4});
    fprintf(f, '\\expandafter\\def\\csname HWcenter%d\\endcsname{%.2f}\n', s,row{6});
    fprintf(f, '\\expandafter\\def\\csname HWchannel%d\\endcsname{%.2f}\n', s,row{5});
end
fprintf(f, '\\newcommand{\\VafRows}{%%\n');
for j = 1:numel(ranks)
    fprintf(f, '\\lr{%d}',ranks(j));
    for s = 1:3
        for a = 1:2
            g = result.groups(s,j,a);
            fprintf(f, ' & \\lr{%.2f}',g.runs(g.best).vaf);
        end
    end
    fprintf(f,'\\\\\n');
end
fprintf(f, '}\n');

fprintf(f, '\\newcommand{\\SelectionRows}{%%\n');
for s = 1:3
    j = result.selected(s);
    k = ranks(j);
    row = result.selection([result.selection{:,1}]==s & [result.selection{:,2}]==k,:);
    increment = sprintf('%.2f',row{7});
    if isnan(row{7}), increment = '--'; end
    fprintf(f, '\\lr{P%d} & \\lr{%d} & \\lr{%s} & \\lr{%.2f} & \\lr{%.2f} & \\lr{%.2f} & \\lr{%s}\\\\\n', ...
        s,k,methodName(row{3}),row{4},row{5},row{6},increment);
end
fprintf(f, '}\n');

fprintf(f, '\\newcommand{\\StabilityRows}{%%\n');
rows = result.summary;
for s = 1:3
    subset = rows([rows{:,1}]==s & [rows{:,2}]==ranks(result.selected(s)),:);
    for a = 1:size(subset,1)
        r = subset(a,:);
        fprintf(f, '\\lr{P%d} & \\lr{%d} & \\lr{%s} & \\lr{%.2f} & \\lr{%.3f} & \\lr{%.2f--%.2f} & \\lr{%.2f} & \\lr{%.2f} & \\lr{%.2f}\\\\\n', ...
            r{1},r{2},methodName(r{3}),r{6},r{7},r{8},r{9},r{12},r{14},r{16});
    end
end
fprintf(f, '}\n');

fprintf(f, '\\newcommand{\\FactorsRows}{%%\n');
rows = result.factors;
for s = 1:3
    j = result.selected(s);
    subset = rows([rows{:,1}]==s & [rows{:,2}]==ranks(j) & ...
        string(rows(:,3)')==settings.algorithms(result.winning(s,j)),:);
    for i = 1:size(subset,1)
        r = subset(i,:);
        fprintf(f, '\\lr{P%d/S%d} & \\lr{%s} & \\lr{%d} & \\lr{%s} & \\lr{%s}\\\\\n', ...
            s,r{4},r{6},r{7},strrep(r{8},' ', ', '),r{9});
    end
end
fprintf(f, '}\n');

rows = result.matching;
selected = rows(string(rows(:,1))=="Selected",:);
fprintf(f, '\\newcommand{\\PairRows}{%%\n');
for i = 1:size(selected,1)
    r = selected(i,:);
    if r{6} == 0
        left = '--';
    else
        left = sprintf('P%d/S%d',r{2},r{6});
    end
    if r{7} == 0
        right = '--';
    else
        right = sprintf('P%d/S%d',r{3},r{7});
    end
    if r{6} == 0 || r{7} == 0
        scores = '\lr{--} & \lr{--} & \lr{--} & \lr{--}';
    else
        scores = sprintf('\\lr{%.2f} & \\lr{%.2f} & \\lr{%.2f} & \\lr{%+d}',r{8:11});
    end
    fprintf(f, '\\lr{%s} & \\lr{%s} & %s\\\\\n',left,right,scores);
end
fprintf(f, '}\n');

fprintf(f, '\\newcommand{\\CommonRows}{%%\n');
for pair = nchoosek(1:3,2)'
    s = pair(1);
    t = pair(2);
    fprintf(f,'\\lr{P%d/P%d}',s,t);
    for mode = ["Selected", "Common_mult", "Common_als"]
        idx = string(rows(:,1))==mode & [rows{:,2}]'==s & [rows{:,3}]'==t & ...
            [rows{:,6}]'>0 & [rows{:,7}]'>0;
        w = [rows{idx,8}];
        c = [rows{idx,9}];
        p = [rows{idx,10}];
        count = nnz(w >= settings.similarWeight & p >= settings.similarTime);
        fprintf(f,' & \\lr{%.2f / %.2f / %d}',mean(w),mean(c),count);
    end
    fprintf(f,'\\\\\n');
end
fprintf(f,'}\n');
end

function name = methodName(algorithm)
if algorithm == "als"
    name = 'ALS';
else
    name = 'MU';
end
end
