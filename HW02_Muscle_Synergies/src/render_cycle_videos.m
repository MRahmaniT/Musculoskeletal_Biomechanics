function render_cycle_videos(result, resultDir)
% Render the stored NNMF fits and one normalized gait cycle as two MP4s.
width = 1920;
height = 1088;
fps = 24;
encoder = "ffmpeg";
if ismac && isfile("/opt/homebrew/bin/ffmpeg")
    encoder = "/opt/homebrew/bin/ffmpeg";
end
lastSample = numel(result.subjects(1).phase)-1;
cycle = [zeros(1,12), linspace(0,lastSample,168), repmat(lastSample,1,12)];
colors = [18 94 167; 175 73 18; 15 120 90; 118 67 162; ...
    154 61 88; 77 103 107; 89 92 38]/255;
traceColors = [29 73 112; 177 81 30]/255;
ink = [18 35 52]/255;
muted = [69 87 101]/255;
for mode = ["brief","complete"]
    fullView = mode == "complete";
    folder = fullfile(resultDir,'animations',mode);
    if ~isfolder(folder), mkdir(folder); end
    paperSize = [width height]/96;
    fig = figure('Visible','off','Color',[.943 .961 .974],'InvertHardcopy','off', ...
        'Units','pixels','Position',[40 40 width height], ...
        'PaperUnits','inches','PaperPositionMode','manual', ...
        'PaperPosition',[0 0 paperSize],'PaperSize',paperSize);
    closeFigure = onCleanup(@() close(fig));
    layout = axes(fig,'Units','normalized','Position',[0 0 1 1], ...
        'XLim',[0 1],'YLim',[0 1],'Visible','off');
    hold(layout,'on');
    heading = 'Gait cycle | synergy activation';
    subtitle = 'Peak-normalized activation for each participant''s selected NNMF model';
    if fullView
        heading = 'Gait cycle | activation and EMG fit';
        subtitle = 'Selected synergies and the lowest-VAF channel for each participant';
    end
    label(layout,.045,.950,heading,29,ink,'bold');
    label(layout,.045,.908,subtitle,15,muted,'normal');
    label(layout,.818,.939,'Cycle progress',13,muted,'bold');
    plot(layout,[.819 .948],[.911 .911],'-','Color',[.76 .82 .86],'LineWidth',5);
    legendCount = max(result.settings.ranks(result.selected));
    for j = 1:legendCount
        x = .052 + (j-1)*.067;
        plot(layout,[x x+.021],[.859 .859],'-','Color',colors(j,:),'LineWidth',3);
        label(layout,x+.026,.859,sprintf('S%d',j),13,ink,'bold');
    end
    if fullView
        plot(layout,[.576 .601],[.859 .859],'-','Color',traceColors(1,:),'LineWidth',3);
        label(layout,.607,.859,'Course EMG',13,ink,'normal');
        plot(layout,[.720 .745],[.859 .859],'--','Color',traceColors(2,:),'LineWidth',3);
        label(layout,.751,.859,'NNMF reconstruction',13,ink,'normal');
    end

    plots = struct('position',{},'upper',{},'samples',{},'colors',{});
    for s = 1:3
        bottom = .596 - (s-1)*.248;
        rectangle(layout,'Position',[.040 bottom .920 .227],'Curvature',.04, ...
            'FaceColor','white','EdgeColor',[.82 .86 .89]);
        rank = result.selected(s);
        method = result.winning(s,rank);
        group = result.groups(s,rank,method);
        fit = group.runs(group.best);
        methods = {'MU','ALS'};
        label(layout,.062,bottom+.193,sprintf('P%d  |  %d synergies  |  %s', ...
            s,size(fit.C,1),methods{method}),17,ink,'bold');
        if fullView
            activationPosition = [.086 bottom+.051 .414 .108];
        else
            activationPosition = [.086 bottom+.051 .834 .108];
        end
        phase = result.subjects(s).phase;
        values = fit.C ./ max(max(fit.C,[],2),eps);
        plotAxes(fig,activationPosition,1.05,phase,values,colors,ink,[]);
        plots(end+1) = struct('position',activationPosition,'upper',1.05, ...
            'samples',values,'colors',colors(1:size(values,1),:)); %#ok<AGROW>
        if fullView
            [vaf,channel] = min(fit.channelVAF);
            label(layout,.569,bottom+.193,sprintf('M%02d  |  VAF %.1f%%',channel,vaf),17,ink,'bold');
            emg = result.subjects(s).emg;
            reconstructed = fit.W(channel,:)*fit.C;
            values = [emg(channel,:);reconstructed];
            upper = max(1.05,max(values,[],'all')*1.04);
            emgPosition = [.584 bottom+.051 .336 .108];
            plotAxes(fig,emgPosition,upper,phase,values,traceColors,ink,2);
            plots(end+1) = struct('position',emgPosition,'upper',upper, ...
                'samples',values,'colors',traceColors); %#ok<AGROW>
        end
    end
    label(layout,.045,.043,'Horizontal axes show percent of the normalized gait cycle. Playback speed is illustrative.', ...
        13,muted,'normal');
    drawnow;
    background = print(fig,'-RGBImage','-r96');
    assert(isequal(size(background),[height width 3]),'Unexpected video canvas size.');
    frames = tempname;
    mkdir(frames);
    removeFrames = onCleanup(@() rmdir(frames,'s'));
    rgb = uint8(round(255*ink));
    for index = 1:numel(cycle)
        progress = cycle(index);
        frame = background;
        barStart = round(.819*width);
        barEnd = barStart + round(.129*width*progress/lastSample);
        barRow = round((1-.911)*height);
        frame(barRow-2:barRow+2,barStart:barEnd,:) = ...
            repmat(reshape(rgb,1,1,3),5,barEnd-barStart+1,1);
        for panel = plots
            frame = markCycle(frame,panel,progress,lastSample,rgb);
        end
        imwrite(frame,fullfile(frames,sprintf('%04d.png',index)));
    end
    file = fullfile(folder,'synergy_cycle_'+mode+'.mp4');
    % Software encoding keeps the MATLAB RGB frames intact on macOS.
    movie = fullfile(frames,'cycle.mp4');
    command = sprintf(['"%s" -hide_banner -loglevel error -framerate %d -i "%s" ' ...
        '-c:v libx264 -pix_fmt yuv420p -preset fast -crf 18 -movflags +faststart ' ...
        '-threads 2 "%s"'],encoder,fps,fullfile(frames,'%04d.png'),movie);
    [status, message] = system(command);
    assert(status==0,'FFmpeg encoding failed. Verify that FFmpeg is installed. %s',message);
    movefile(movie,file,'f');
    clear removeFrames closeFigure
end
end

function label(ax,x,y,value,fontSize,color,weight)
text(ax,x,y,value,'FontName','Helvetica','FontSize',fontSize, ...
    'FontWeight',weight,'VerticalAlignment','middle','Color',color);
end

function plotAxes(fig,position,upper,phase,values,colors,ink,dashed)
ax = axes(fig,'Position',position,'FontName','Helvetica','FontSize',13, ...
    'Color',[.975 .983 .990],'XColor',ink,'YColor',ink,'LineWidth',.8, ...
    'XLim',[0 numel(phase)],'YLim',[0 upper],'XTick',0:20:100, ...
    'YTick',[0 .5 1],'TickDir','out','Box','off','GridAlpha',.15);
ax.XTickLabel = compose('%d%%',ax.XTick);
hold(ax,'on');
grid(ax,'on');
for j = 1:size(values,1)
    style = '-';
    if any(j==dashed), style = '--'; end
    plot(ax,phase,values(j,:),style,'Color',colors(j,:),'LineWidth',2.2);
end
end

function frame = markCycle(frame,panel,progress,lastSample,ink)
[h,w,~] = size(frame);
p = panel.position;
x = round(w*(p(1) + p(3)*progress/(lastSample+1)));
base = h*(1-p(2));
span = h*p(4);
ys = round(base-span):round(base);
frame(ys,x:x+2,:) = repmat(reshape(ink,1,1,3),numel(ys),3,1);
index = floor(progress)+1;
fraction = progress-floor(progress);
values = (1-fraction)*panel.samples(:,index) + fraction*panel.samples(:,min(index+1,lastSample+1));
[dx,dy] = meshgrid(-7:7);
outer = dx.^2+dy.^2<=49;
inner = dx.^2+dy.^2<=25;
for j = 1:numel(values)
    y = round(base-span*values(j)/panel.upper);
    rows = y-7:y+7;
    cols = x-7:x+7;
    for channel = 1:3
        patch = frame(rows,cols,channel);
        patch(outer) = 255;
        patch(inner) = uint8(round(255*panel.colors(j,channel)));
        frame(rows,cols,channel) = patch;
    end
end
end
