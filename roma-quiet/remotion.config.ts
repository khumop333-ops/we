import {Config} from '@remotion/cli/config';

Config.setOverwriteOutput(true);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(96);
Config.setDelayRenderTimeoutInMilliseconds(120000);
Config.setConcurrency(2);
