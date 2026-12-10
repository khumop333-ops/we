import {Config} from '@remotion/cli/config';

Config.setOverwriteOutput(true);
Config.setVideoImageFormat('jpeg');
// Font loading + heavy DOM scenes: give delayRender plenty of headroom.
Config.setDelayRenderTimeoutInMilliseconds(120000);
