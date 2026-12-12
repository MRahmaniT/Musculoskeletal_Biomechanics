function plot_results(result, resultDir, makeVideos)
% Generate a compact report set and a full set of diagnostic graphics.
if nargin < 3, makeVideos = true; end
brief = fullfile(resultDir,'figures','brief');
complete = fullfile(resultDir,'figures','complete');
folders = {brief,complete};
for s = 1:3, folders{end+1} = fullfile(complete,sprintf('P%d',s)); end %#ok<AGROW>
for i = 1:numel(folders)
    if ~isfolder(folders{i}), mkdir(folders{i}); end
end
palette = [0.07 0.39 0.55; 0.84 0.31 0.12; 0.20 0.55 0.39; ...
    0.52 0.35 0.67; 0.70 0.48 0.12; 0.40 0.49 0.58; 0.78 0.26 0.44];
rankVAF(result, brief, palette);
for s = 1:3
    kIndex = result.selected(s);
    method = result.winning(s,kIndex);
    folder = fullfile(complete,sprintf('P%d',s));
    selected = bestFit(result.groups(s,kIndex,method));
    selectedFit(result, s, selected, method, brief, palette);
    reconstruction(result, s, selected, folder, palette);
    stability(result, s, folder, palette);
    for j = 1:numel(result.settings.ranks)
        for a = 1:2
            factorGrid(result, s, bestFit(result.groups(s,j,a)), a, folder, palette);
        end
    end
end
similarity(result, brief, complete);
if makeVideos
    makeCycleVideos(result, resultDir, palette);
end
end

function rankVAF(r, folder, colors)
f = canvas(1140,730);
t = tiledlayout(f,2,3,'TileSpacing','compact','Padding','compact');
title(t,'Reconstruction quality and chosen model order','FontWeight','bold','FontSize',17);
subtitle(t,'Best of 20 independent starts per solver and rank','FontSize',12);
summary = r.summary;
x = r.settings.ranks;
for s = 1:3
    ax = nexttile(t,s);
    hold(ax,'on');
    ax2 = nexttile(t,s+3);
    hold(ax2,'on');
    for a = 1:2
        rows = summary([summary{:,1}]==s & string(summary(:,3)')==r.settings.algorithms(a),:);
        plot(ax,x,[rows{:,5}],'-o','Color',colors(a,:),'MarkerFaceColor',colors(a,:), ...
            'LineWidth',1.8,'DisplayName',methodName(a));
        plot(ax2,x,[rows{:,10}],'-o','Color',colors(a,:),'MarkerFaceColor',colors(a,:), ...
            'LineWidth',1.8,'DisplayName',methodName(a));
    end
    yline(ax,r.settings.minGlobal,':','Color',[.4 .42 .48],'HandleVisibility','off');
    yline(ax2,r.settings.minCentered,':','Color',[.4 .42 .48],'HandleVisibility','off');
    for q = [ax,ax2]
        xline(q,x(r.selected(s)),'--','Color',[.25 .28 .33],'HandleVisibility','off');
        xlim(q,[1.8 7.2]); xticks(q,x);
        style(q);
    end
    ylim(ax,[min(87,min([summary{:,5}])-0.5) 100.3]);
    ylim(ax2,[min(20,min([summary{:,10}])-2) 102]);
    title(ax,sprintf('Participant P%d',s));
    xlabel(ax2,'Number of synergies');
    if s == 1
        ylabel(ax,'VAF (%)');
        ylabel(ax2,'Centered VAF (%)');
    end
    if s == 3, legend(ax,'Location','southeast','Box','off'); end
end
savePlot(f,fullfile(folder,'01_vaf_and_rank.png'));
end

function selectedFit(r, s, fit, a, folder, colors)
k = size(fit.W,2);
f = canvas(1200,575);
t = tiledlayout(f,1,2,'TileSpacing','compact','Padding','compact');
title(t,sprintf('Participant P%d | %d synergies | %s',s,k,methodName(a)), ...
    'FontWeight','bold','FontSize',17);
subtitle(t,'Weights and activation timing for the selected model','FontSize',12);
ax = nexttile(t);
imagesc(ax,1:k,1:16,fit.W,[0 1]);
set(ax,'XTick',1:k,'XTickLabel',compose('S%d',1:k),'YTick',1:16, ...
    'YTickLabel',compose('M%02d',1:16),'TickLength',[0 0]);
axis(ax,'tight'); colormap(ax,parula(128));
b = colorbar(ax); b.Label.String = 'Peak-normalized weight';
title(ax,'Muscle weighting');
[chan,fac] = find(fit.W >= r.settings.dominant);
hold(ax,'on');
scatter(ax,fac,chan,13,'o','MarkerEdgeColor','w','LineWidth',0.8);
ax2 = nexttile(t);
hold(ax2,'on');
for j = 1:k
    c = fit.C(j,:) / max(max(fit.C(j,:)),eps);
    plot(ax2,0:99,c,'Color',colors(j,:),'LineWidth',2,'DisplayName',sprintf('S%d',j));
end
cycleAxis(ax2,r);
yline(ax2,r.settings.active,':','Color',[.35 .4 .45],'HandleVisibility','off');
ylim(ax2,[0 1.10]); ylabel(ax2,'Activation / synergy peak');
title(ax2,'Activation timing');
legend(ax2,'Location','southoutside','Orientation','horizontal','Box','off');
savePlot(f,fullfile(folder,sprintf('02_P%d_selected_synergies.png',s)));
end

function factorGrid(r,s,fit,a,folder,colors)
k = size(fit.W,2);
f = canvas(1350, 170*k+126);
t = tiledlayout(f,k,2,'TileSpacing','compact','Padding','compact');
title(t,sprintf('P%d | %s | k = %d | VAF %.2f%%',s,methodName(a),k,fit.vaf),'FontSize',17);
subtitle(t,'Dominant weights are colored. Shaded activation samples meet the 50% peak rule.', ...
    'FontSize',11);
maxC = max(fit.C,[],'all');
for j = 1:k
    w = fit.W(:,j);
    c = fit.C(j,:);
    peak = max(c);
    ax = nexttile(t);
    b = bar(ax,1:16,w,.74,'FaceColor','flat','EdgeColor','none');
    b.CData = repmat([.72 .79 .83],16,1);
    b.CData(w>=r.settings.dominant,:) = repmat(colors(j,:),nnz(w>=r.settings.dominant),1);
    yline(ax,r.settings.dominant,':','Color',[.35 .4 .45]);
    xlim(ax,[.4 16.6]); ylim(ax,[0 1.12]); xticks(ax,1:16);
    xticklabels(ax,compose('M%02d',1:16));
    style(ax);
    ylabel(ax,sprintf('S%d weight',j));
    if j == 1, title(ax,'Normalized muscle weights'); end
    ax = nexttile(t);
    hold(ax,'on');
    qualified = c;
    qualified(c < r.settings.active*peak) = NaN;
    area(ax,0:99,qualified,'FaceColor',colors(j,:),'FaceAlpha',.25, ...
        'EdgeColor','none','ShowBaseLine','off');
    plot(ax,0:99,c,'LineWidth',1.7,'Color',colors(j,:));
    ylim(ax,[0 1.08*maxC]);
    cycleAxis(ax,r);
    ylabel(ax,sprintf('S%d activation',j));
    if j == 1, title(ax,'Activation coefficient'); end
    if j < k, xlabel(ax,''); end
end
savePlot(f,fullfile(folder,sprintf('%s_k%d_factors.png',lower(methodName(a)),k)));
end

function reconstruction(r,s,fit,folder,colors)
c = r.subjects(s).emg;
est = fit.W*fit.C;
f = canvas(1430,1050);
t = tiledlayout(f,4,4,'TileSpacing','compact','Padding','compact');
title(t,sprintf('Participant P%d | observed and reconstructed EMG',s),'FontSize',17);
subtitle(t,'Blue: supplied EMG after nonnegativity correction | Orange dashed: NNMF fit');
for j = 1:16
    ax = nexttile(t);
    hold(ax,'on');
    plot(ax,0:99,c(j,:),'Color',colors(1,:),'LineWidth',1.5);
    plot(ax,0:99,est(j,:),'--','Color',colors(2,:),'LineWidth',1.5);
    xlim(ax,[0 100]); ylim(ax,[0 max(1.05,max(est,[],'all')*1.04)]);
    xticks(ax,0:25:100); style(ax);
    title(ax,sprintf('M%02d | VAF %.1f%%',j,fit.channelVAF(j)));
    if mod(j-1,4)==0, ylabel(ax,'EMG level'); end
    if j > 12, xlabel(ax,'Cycle (%)'); end
end
savePlot(f,fullfile(folder,'selected_emg_reconstruction.png'));
end

function stability(r,s,folder,colors)
f = canvas(1320,720);
t = tiledlayout(f,2,3,'TileSpacing','compact','Padding','compact');
title(t,sprintf('Participant P%d | sensitivity to random initialization',s),'FontSize',17);
subtitle(t,'Each marker is one start. Horizontal lines indicate sample means.');
fields = [2 7 8];
titles = ["Reconstruction VAF (%)","Mean weight cosine","Mean activation cosine"];
for a = 1:2
    for m = 1:3
        ax = nexttile(t); hold(ax,'on');
        for j = 1:numel(r.settings.ranks)
            k = r.settings.ranks(j);
            v = reshape(r.runMetrics(s,j,a,:,fields(m)),1,[]);
            jitter = 0.24*((1:numel(v))-(numel(v)+1)/2)/numel(v);
            scatter(ax,k+jitter,v,20,colors(a,:),'filled','MarkerFaceAlpha',.52);
            avg = mean(v,'omitnan');
            plot(ax,k+[-.18 .18],[avg avg],'Color',[.1 .15 .23],'LineWidth',1.3);
        end
        xlim(ax,[1.7 7.3]); xticks(ax,r.settings.ranks);
        style(ax); title(ax,sprintf('%s | %s',methodName(a),titles(m)));
        if a == 2, xlabel(ax,'Number of synergies'); end
        if m > 1, ylim(ax,[0 1.04]); end
    end
end
savePlot(f,fullfile(folder,'restart_stability.png'));
end

function similarity(r,brief,complete)
for mode = ["Selected","Common_mult","Common_als"]
    f = canvas(1200,660);
    t = tiledlayout(f,2,3,'TileSpacing','compact','Padding','compact');
    heading = "Between-participant similarity | selected ranks";
    if mode=="Common_mult", heading = "Between-participant similarity | common rank, MU"; end
    if mode=="Common_als", heading = "Between-participant similarity | common rank, ALS"; end
    title(t,heading,'FontSize',17);
    subtitle(t,'One-to-one matches maximize weight cosine. A square marks each assigned pair.');
    rows = r.matching;
    pairs = nchoosek(1:3,2);
    for i = 1:3
        s = pairs(i,1); q = pairs(i,2);
        modeRows = rows(string(rows(:,1))==mode & [rows{:,2}]'==s & [rows{:,3}]'==q,:);
        j = find(r.settings.ranks==modeRows{1,4}); h = find(r.settings.ranks==modeRows{1,5});
        a = r.winning(s,j); b = r.winning(q,h);
        if mode=="Common_mult", a=1; b=1; end
        if mode=="Common_als", a=2; b=2; end
        left = bestFit(r.groups(s,j,a)); right = bestFit(r.groups(q,h,b));
        matrices = {unitRows(left.W')*unitRows(right.W')',unitRows(left.C)*unitRows(right.C)'};
        for m = 1:2
            ax = nexttile(t,i+3*(m-1)); hold(ax,'on');
            x = matrices{m};
            tags = ["Weight cosine","Activation cosine"];
            drawMatrix(ax,x,s,q,tags(m),modeRows);
        end
    end
    if mode=="Selected"
        path = fullfile(brief,'03_between_participant_matches.png');
    else
        path = fullfile(complete,lower(mode)+"_similarity.png");
    end
    savePlot(f,path);
end
end

function drawMatrix(ax,x,s,q,tag,rows)
[n,m] = size(x);
imagesc(ax,1:m,1:n,x,[0 1]);
colormap(ax,parula(128));
set(ax,'YDir','reverse','XTick',1:m,'XTickLabel',compose('S%d',1:m), ...
    'YTick',1:n,'YTickLabel',compose('S%d',1:n),'TickLength',[0 0]);
axis(ax,[.5 m+.5 .5 n+.5]);
axis(ax,'equal'); axis(ax,'tight');
title(ax,sprintf('P%d / P%d | %s',s,q,tag));
xlabel(ax,sprintf('P%d',q)); ylabel(ax,sprintf('P%d',s));
for y = 1:n
    for z = 1:m
        color = [.07 .11 .18];
        if x(y,z) < 0.52, color = [1 1 1]; end
        text(ax,z,y,sprintf('%.2f',x(y,z)),'HorizontalAlignment','center', ...
            'FontSize',8,'Color',color,'Clipping','on');
    end
end
for j = 1:size(rows,1)
    y = rows{j,6}; z = rows{j,7};
    if y > 0 && z > 0
        rectangle(ax,'Position',[z-.46 y-.46 .92 .92], ...
            'EdgeColor',[.94 .36 .15],'LineWidth',1.6);
    end
end
end

function x = unitRows(x)
x = x ./ max(vecnorm(x,2,2),eps);
end

function makeCycleVideos(r,folder,colors)
for mode = ["brief","complete"]
    path = fullfile(folder,'animations',mode);
    if ~isfolder(path), mkdir(path); end
    f = canvas(1120,700);
    cleanup = onCleanup(@() closeIfOpen(f));
    columns = 1 + (mode=="complete");
    t = tiledlayout(f,3,columns,'TileSpacing','compact','Padding','compact');
    heading = title(t,'One normalized gait cycle','FontSize',17);
    subtitle(t,'Playback uses an illustrative time scale. Input duration is unavailable.');
    cursors = gobjects(1,3*columns);
    for s = 1:3
        k = r.selected(s);
        g = r.groups(s,k,r.winning(s,k));
        fit = bestFit(g);
        idx = (s-1)*columns+1;
        ax = nexttile(t,idx); hold(ax,'on');
        for j = 1:size(fit.C,1)
            y = fit.C(j,:)/max(max(fit.C(j,:)),eps);
            plot(ax,0:99,y,'LineWidth',1.6,'Color',colors(j,:), ...
                'DisplayName',sprintf('S%d',j));
        end
        cycleAxis(ax,r); ylim(ax,[0 1.05]);
        title(ax,sprintf('P%d | synergy timing',s));
        ylabel(ax,'Relative activation');
        legend(ax,'Location','eastoutside','Box','off');
        cursors(idx) = xline(ax,0,'k','LineWidth',1.4,'HandleVisibility','off');
        if columns == 2
            ax = nexttile(t,idx+1); hold(ax,'on');
            [~, channel] = min(fit.channelVAF);
            emg = r.subjects(s).emg;
            y = fit.W*fit.C;
            plot(ax,0:99,emg(channel,:),'Color',colors(1,:),'LineWidth',1.5,'DisplayName','Input');
            plot(ax,0:99,y(channel,:),'--','Color',colors(2,:),'LineWidth',1.5,'DisplayName','Fit');
            ylim(ax,[0 max(1.05,max(y(channel,:))*1.04)]); cycleAxis(ax,r);
            title(ax,sprintf('P%d | hardest-to-fit channel M%02d',s,channel));
            ylabel(ax,'EMG level');
            legend(ax,'Location','eastoutside','Box','off');
            cursors(idx+1) = xline(ax,0,'k','LineWidth',1.4,'HandleVisibility','off');
        end
    end
    out = fullfile(path,'synergy_cycle_'+mode+'.mp4');
    writer = VideoWriter(out,'MPEG-4');
    writer.FrameRate = 20;
    writer.Quality = 86;
    open(writer);
    closeWriter = onCleanup(@() close(writer));
    for elapsed = [0:2:98 99 99 99 99 99 99 99 99 99]
        heading.String = sprintf('One normalized gait cycle  |  %02d%%',elapsed);
        for c = cursors
            c.Value = elapsed;
        end
        frame = print(f,'-RGBImage','-r90');
        writeVideo(writer,frame);
    end
    clear closeWriter cleanup
end
end

function closeIfOpen(f)
if isgraphics(f), close(f); end
end

function cycleAxis(ax,r)
xlim(ax,[0 100]); xticks(ax,0:20:100);
for e = r.settings.phaseEdges(2:end-1)
    xline(ax,e,':','Color',[.77 .79 .81],'HandleVisibility','off');
end
xlabel(ax,'Normalized cycle (%)'); style(ax);
end

function style(ax)
set(ax,'Box','off','FontName','Helvetica','FontSize',10,'LineWidth',.8, ...
    'XColor',[.22 .26 .33],'YColor',[.22 .26 .33],'TickDir','out','Layer','top');
grid(ax,'on'); ax.GridAlpha = .12;
end

function f = canvas(w,h)
f = figure('Visible','off','Color','white','Units','pixels', ...
    'Position',[50 50 w h],'PaperPositionMode','auto');
end

function savePlot(f,path)
cleanup = onCleanup(@() closeIfOpen(f));
exportgraphics(f,path,'Resolution',155,'BackgroundColor','white');
end

function fit = bestFit(g)
fit = g.runs(g.best);
end

function name = methodName(a)
names = {'MU','ALS'};
name = names{a};
end
