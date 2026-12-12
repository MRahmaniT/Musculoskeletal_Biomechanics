function test_outputs(resultDir, checkVisuals)
% Verify the saved fits, selected ranks, exported tables, and visual inventory.
root = fileparts(fileparts(mfilename('fullpath')));
if nargin < 1 || isempty(resultDir), resultDir = fullfile(root, 'results', 'course'); end
if nargin < 2, checkVisuals = true; end
loaded = load(fullfile(resultDir, 'processed', 'synergy_analysis.mat'), 'result');
r = loaded.result;
expectedSHA = 'e2aa146a47bfd5e8e7e46c243d0d1925152095630718884bb0998dfbc8274cab';
assert(strcmp(r.inputSHA256,expectedSHA), 'Input differs from the original course file.');
assert(isequal(size(r.groups),[3 6 2]));
assert(isequal(r.corrections(:,1:3),[3 4 64;3 4 65]) && all(r.corrections(:,5)==0));
assert(abs(r.corrections(1,4)+0.00560665602405969) < 1e-14);
assert(abs(r.corrections(2,4)+0.00258803499651588) < 1e-14);
assert(isequal(r.settings.ranks(r.selected),[5 5 5]));
assert(max(abs(r.bestVAF(:,4)-[98.7643;98.9035;97.7564])) < 0.06);
assert(all(diff(r.bestVAF,1,2)>0,'all'));

tables = fullfile(resultDir,'tables');
summary = readtable(fullfile(tables,'vaf_and_stability.csv'), 'TextType','string');
rr = readtable(fullfile(tables,'restart_runs.csv'), 'TextType','string');
factors = readtable(fullfile(tables,'factor_summary.csv'), 'TextType','string');
pairs = readtable(fullfile(tables,'similarity_matches.csv'), 'TextType','string');
assert(height(rr)==720 && height(summary)==36 && height(factors)==162);
assert(height(pairs(pairs.Comparison=="Selected",:))==15);
for s = 1:3
    x = r.subjects(s).emg;
    assert(isequal(size(x),[16 100]) && all(x>=0,'all'));
    folder = fullfile(tables,sprintf('P%d',s));
    for j = 1:6
        k = r.settings.ranks(j);
        for a = 1:2
            g = r.groups(s,j,a);
            method = r.settings.algorithms(a);
            logs = rr(rr.Subject==s & rr.K==k & rr.Algorithm==method,:);
            assert(height(logs)==20 && numel(unique(logs.Seed))==20);
            assert(nnz(logs.IsBest)==1 && logs.Run(logs.IsBest==1)==g.best);
            rollup = summary(summary.Subject==s & summary.K==k & summary.Algorithm==method,:);
            assert(abs(std(logs.VAF)-rollup.SDVAF)<1e-10);
            assert(abs(mean(logs.VAF)-rollup.MeanVAF)<1e-10);
            best = g.runs(g.best);
            assert(best.vaf==max([g.runs.vaf]));
            for fit = g.runs
                assert(isequal(size(fit.W),[16 k]) && isequal(size(fit.C),[k 100]));
                assert(all(fit.W>=0,'all') && all(fit.C>=0,'all'));
                err = sum((x-fit.W*fit.C).^2, 2);
                trueVaf = 100*(1-sum(err)/sum(x.^2,'all'));
                assert(abs(fit.vaf-trueVaf)<1e-10);
                assert(max(abs(fit.channelVAF-100*(1-err./sum(x.^2,2))))<1e-10);
                limits = max(fit.W,[],1);
                assert(all(limits==0 | abs(limits-1)<1e-12));
            end
            logs = sortrows(logs,'Seed');
            if a == 1
                multSeeds = logs.Seed;
            else
                assert(isequal(logs.Seed,multSeeds));
            end
            tag = sprintf('%s_k%d',method,k);
            wc = readmatrix(fullfile(folder,[tag '_W.csv']));
            cc = readmatrix(fullfile(folder,[tag '_C.csv']));
            recon = readmatrix(fullfile(folder,[tag '_reconstruction.csv']));
            assert(max(abs(wc(:,2:end)-best.W),[],'all') < 1e-12);
            assert(isequal(cc(:,1)',0:99));
            assert(max(abs(cc(:,2:end)'-best.C),[],'all') < 1e-12);
            assert(max(abs(recon(:,2:end)' - wc(:,2:end)*cc(:,2:end)'),[],'all') < 1e-12);
        end
    end
end
for mode = ["Selected","Common_mult","Common_als"]
    for duo = nchoosek(1:3,2)'
        p = pairs(pairs.Comparison==mode & pairs.SubjectA==duo(1) & pairs.SubjectB==duo(2),:);
        assert(height(p)==5 && numel(unique(p.SynergyA))==5 && numel(unique(p.SynergyB))==5);
        assert(all(p.WeightCosine>=0 & p.WeightCosine<=1));
        assert(all(p.TimeCosine>=0 & p.TimeCosine<=1));
        assert(all(p.TimePearson>=-1 & p.TimePearson<=1));
    end
end
if checkVisuals
    assert(numel(dir(fullfile(resultDir,'figures','brief','*.png')))==5);
    assert(numel(dir(fullfile(resultDir,'figures','complete','*','*.png')))==42);
    assert(numel(dir(fullfile(resultDir,'figures','complete','*.png')))==2);
    for mode = ["brief","complete"]
        file = fullfile(resultDir,'animations',mode,'synergy_cycle_'+mode+'.mp4');
        info = dir(file);
        assert(isscalar(info) && info.bytes>1000,'Missing or incomplete animation.');
        % macOS MATLAB started without the JVM cannot decode these MP4 files.
        if usejava('jvm')
            v = VideoReader(file);
            assert(abs(v.Duration-8) < .1 && abs(v.FrameRate-24) < .05 ...
                && v.Width==1920 && v.Height==1088 && hasFrame(v));
            first = readFrame(v);
            v.CurrentTime = 4;
            second = readFrame(v);
            assert(nnz(first~=second)>1000,'The animation cursor did not move.');
        end
    end
end
fprintf('HW02 audit passed: 720 fits, 36 best-fit exports, and 15 selected cross-subject pairs.\n');
end
