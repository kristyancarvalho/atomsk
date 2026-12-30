package state

import (
	"net"
	"time"

	"github.com/jfreymuth/pulse/proto"
)

// audioClient talks to pipewire-pulse (or PulseAudio) and reconnects when the server restarts.
type audioClient struct {
	client     *proto.Client
	connection net.Conn
}

func (a *audioClient) request(arguments proto.RequestArgs, reply proto.Reply) bool {
	if a.client == nil {
		client, connection, err := proto.Connect("")
		if err != nil {
			return false
		}
		client.SetTimeout(time.Second)
		name := proto.PropList{"application.name": proto.PropListString("atomskd")}
		if err := client.Request(&proto.SetClientName{Props: name}, &proto.SetClientNameReply{}); err != nil {
			connection.Close()
			return false
		}
		a.client, a.connection = client, connection
	}
	if err := a.client.Request(arguments, reply); err != nil {
		// A server error such as "no such device" leaves the connection usable.
		if _, ok := err.(proto.Error); !ok {
			a.connection.Close()
			a.client = nil
		}
		return false
	}
	return true
}

func percent(volumes proto.ChannelVolumes) int {
	if len(volumes) == 0 {
		return 0
	}
	total := 0.0
	for _, volume := range volumes {
		total += float64(volume)
	}
	return int(total/float64(len(volumes))*100/float64(proto.VolumeNorm) + .5)
}

func (a *audioClient) sink() Volume {
	var reply proto.GetSinkInfoReply
	if !a.request(&proto.GetSinkInfo{SinkIndex: proto.Undefined, SinkName: "@DEFAULT_SINK@"}, &reply) {
		return Volume{}
	}
	return Volume{Available: true, Percent: percent(reply.ChannelVolumes), Muted: reply.Mute}
}

func (a *audioClient) source() Volume {
	var reply proto.GetSourceInfoReply
	if !a.request(&proto.GetSourceInfo{SourceIndex: proto.Undefined, SourceName: "@DEFAULT_SOURCE@"}, &reply) {
		return Volume{}
	}
	return Volume{Available: true, Percent: percent(reply.ChannelVolumes), Muted: reply.Mute}
}
